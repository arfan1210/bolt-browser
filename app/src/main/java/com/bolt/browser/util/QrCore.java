package com.bolt.browser.util;

import java.util.EnumMap;
import java.util.Map;

import com.google.zxing.BarcodeFormat;
import com.google.zxing.BinaryBitmap;
import com.google.zxing.DecodeHintType;
import com.google.zxing.EncodeHintType;
import com.google.zxing.LuminanceSource;
import com.google.zxing.NotFoundException;
import com.google.zxing.RGBLuminanceSource;
import com.google.zxing.Result;
import com.google.zxing.common.GlobalHistogramBinarizer;
import com.google.zxing.common.HybridBinarizer;
import com.google.zxing.qrcode.QRCodeReader;
import com.google.zxing.qrcode.QRCodeWriter;
import com.google.zxing.qrcode.decoder.ErrorCorrectionLevel;

/**
 * v1.3.32 — the QR engine behind the authenticator's Google-transfer flow,
 * split from the Android glue ({@link Qr}) so it compiles standalone for
 * scripts/test_qr.py (decode-from-pixels + encode-to-pixels, both directions
 * exercised offline).
 *
 * Decode: int[] ARGB pixels (exactly what Bitmap.getPixels produces) →
 * RGBLuminanceSource → HybridBinarizer → QRCodeReader with TRY_HARDER.
 * Screenshots of the Google Authenticator export QR are clean, but photos
 * taken of another screen benefit from the extra effort.
 *
 * Encode: text → QR (error correction M — the level Google Authenticator
 * itself uses when showing setup QRs) → int[] ARGB pixels (0xFF000000 /
 * 0xFFFFFFFF) with a 4-module quiet zone, ready for Bitmap.createBitmap.
 */
public final class QrCore {

    private QrCore() {}

    /** Decode a QR code from ARGB pixels. Returns the embedded text or null.
     *  v1.4.32 — THE DUAL-BINARIZER LAW: every leg tries HybridBinarizer
     *  THEN GlobalHistogramBinarizer (dot/rounded/stylized modules binarize
     *  better globally than on Hybrid's adaptive block grid — the
     *  chess.com-style corpse). Order: Hybrid plain, Hybrid invert,
     *  Global plain, Global invert. The extra attempts ride the FAILURE
     *  path only — a clean code still exits on the first attempt. */
    public static String decode(int[] pixels, int width, int height) {
        if (pixels == null || width <= 0 || height <= 0 || pixels.length < width * height) return null;
        try {
            LuminanceSource src = new RGBLuminanceSource(width, height, pixels);
            return decodeDual(src);
        } catch (Throwable t) {
            return null;
        }
    }

    /** v1.4.32 — the dual-binarizer, plain+invert core EVERY leg rides:
     *  Hybrid plain → Hybrid invert → Global plain → Global invert. */
    private static String decodeDual(LuminanceSource src) {
        try {
            QRCodeReader reader = new QRCodeReader();
            Map<DecodeHintType, Object> hints = new EnumMap<>(DecodeHintType.class);
            hints.put(DecodeHintType.TRY_HARDER, Boolean.TRUE);
            hints.put(DecodeHintType.POSSIBLE_FORMATS, java.util.Collections.singletonList(BarcodeFormat.QR_CODE));
            try {
                Result r = reader.decode(new BinaryBitmap(new HybridBinarizer(src)), hints);
                return r.getText();
            } catch (NotFoundException first) {
                try {
                    Result r = reader.decode(new BinaryBitmap(new HybridBinarizer(src.invert())), hints);
                    return r.getText();
                } catch (NotFoundException second) {
                    try {
                        Result r = reader.decode(new BinaryBitmap(new GlobalHistogramBinarizer(src)), hints);
                        return r.getText();
                    } catch (NotFoundException third) {
                        try {
                            Result r = reader.decode(new BinaryBitmap(new GlobalHistogramBinarizer(src.invert())), hints);
                            return r.getText();
                        } catch (Throwable ignored) {
                            return null;
                        }
                    }
                } catch (Throwable ignored) {
                    return null;
                }
            }
        } catch (Throwable t) {
            return null;
        }
    }

    /**
     * v1.3.37 — decode a QR from a RAW LUMINANCE plane (the Y of a camera
     * YUV_420_888 frame, already de-strided by the caller). Goes straight to
     * PlanarYUVLuminanceSource — no int[] ARGB conversion, no extra copy —
     * so live scanning stays cheap on 3 GB devices. Same hint set + inverted
     * retry as the ARGB path. In-plane rotation is fine: the ZXing detector
     * infers orientation from the three finder patterns, so a portrait-held
     * phone reading an upright code (sensor frame rotated 90°) just works.
     * v1.4.26 — THE STYLIZED PASSES (the weak-on-stylized-codes field
     * report): after the plain + inverted attempts, (a) a 2/98-percentile
     * CONTRAST STRETCH of the luma plane (stylized/colored codes with
     * tinted or low-contrast modules binarize far better once the range is
     * blown out) and (b) a HALF-SCALE pass (the ZXing recommendation for
     * big/blurry/dense codes — a nearest-neighbour 2:1 subsample sharpens
     * module edges relative to finder patterns). Each pass carries its own
     * inverted retry. Probe-pinned in scripts/test_v1426.py.
     */
    public static String decodeLuma(byte[] y, int width, int height) {
        if (y == null || width <= 0 || height <= 0 || y.length < width * height) return null;
        String r = decodeLuma2(y, width, height);
        if (r != null) return r;
        // (a) the stretched plane
        try {
            byte[] st = stretchLuma(y, width, height);
            if (st != null) {
                r = decodeLuma2(st, width, height);
                if (r != null) return r;
            }
        } catch (Throwable ignored) {}
        // (b) the half-scale plane
        try {
            int hw = width / 2, hh = height / 2;
            if (hw >= 64 && hh >= 64) {
                byte[] hs = halfLuma(y, width, height);
                if (hs != null) {
                    r = decodeLuma2(hs, hw, hh);
                    if (r != null) return r;
                }
            }
        } catch (Throwable ignored) {}
        // (c) v1.4.33 — THE DOT-CLOSING LEG (the final leg): dot/rounded
        // modules at ~50% duty cycle mis-bin under BOTH binarizers —
        // Hybrid's adaptive block grid and Global's histogram both slice
        // through the dots' soft edges and the finder runs come out
        // speckled. A morphological CLOSING (max-filter then min-filter,
        // 3x3) seals the dots into solid connected blobs before the
        // same dual-binarizer core rides again. Rides the FAILURE path
        // only — a plain QR exits on the first leg (the budget law).
        try {
            byte[] cl = close3x3(y, width, height);
            if (cl != null) {
                r = decodeLuma2(cl, width, height);
                if (r != null) return r;
            }
        } catch (Throwable ignored) {}
        // (d) v1.4.34 — THE QUARTER-SCALE CLOSING LEG: halfLuma twice, the
        // closing morphology, then the dual-binarizer core. The dense-dot
        // class (chess.com-style grids photographed at arm's length)
        // blurs at full AND half scale — the quarter plane sharpens the
        // module edges twice more and the closing merges what remains
        // into solid blobs the binarizers segment. Failure path only
        // (the budget law); the 128-edge keeps the quarter plane >= 64
        // (the ZXing detector floor the half leg carries).
        try {
            int hw = width / 2, hh = height / 2;
            if (hw >= 128 && hh >= 128) {
                byte[] hs = halfLuma(y, width, height);
                int qw = hw / 2, qh = hh / 2;
                if (hs != null && qw >= 64 && qh >= 64) {
                    byte[] qs = halfLuma(hs, hw, hh);
                    if (qs != null) {
                        byte[] cl = close3x3(qs, qw, qh);
                        if (cl != null) {
                            r = decodeLuma2(cl, qw, qh);
                            if (r != null) return r;
                        }
                    }
                }
            }
        } catch (Throwable ignored) {}
        return null;
    }

    /** the dual-binarizer two-attempt core (plain, invert, Global pair)
     *  every luma caller rides. v1.4.32 — Hybrid THEN Global per leg. */
    private static String decodeLuma2(byte[] y, int width, int height) {
        try {
            LuminanceSource src = new com.google.zxing.PlanarYUVLuminanceSource(
                    y, width, height, 0, 0, width, height, false);
            return decodeDual(src);
        } catch (Throwable t) {
            return null;
        }
    }

    /**
     * v1.4.33 — the PRE-CLOSED plane's entry: plain + invert through the
     * dual-binarizer core, for a caller that already ran its own
     * morphology (the live failure leg's dilate-only half-res plane).
     * No extraction, no ladder — the caller owns the geometry; this is
     * the core only. */
    public static String decodeClosed(byte[] y, int width, int height) {
        if (y == null || width <= 0 || height <= 0 || y.length < width * height) return null;
        return decodeLuma2(y, width, height);
    }

    /**
     * v1.4.26 — PURE (probe-pinned): the 2/98-percentile contrast stretch of
     * a luma plane. A 256-bin histogram over the whole plane; lum <= p2
     * maps to 0, lum >= p98 maps to 255, linear between (same law the
     * screen-translate tiles ride). Returns null when the plane is already
     * contrasty (p98 - p2 < 24) or the histogram is degenerate.
     */
    public static byte[] stretchLuma(byte[] y, int width, int height) {
        try {
            if (y == null || width <= 0 || height <= 0 || y.length < width * height) return null;
            int[] hist = new int[256];
            int n = width * height;
            for (int i = 0; i < n; i++) {
                int v = y[i] & 0xFF;
                hist[v]++;
            }
            int p2 = 0, p98 = 255;
            long acc = 0;
            for (int i = 0; i < 256; i++) {
                acc += hist[i];
                if (acc >= (long) n * 2 / 100) { p2 = i; break; }
            }
            acc = 0;
            for (int i = 255; i >= 0; i--) {
                acc += hist[i];
                if (acc >= (long) n * 2 / 100) { p98 = i; break; }
            }
            if (p98 - p2 < 24) return null;
            int[] map = new int[256];
            for (int i = 0; i < 256; i++) {
                int v = (i - p2) * 255 / (p98 - p2);
                map[i] = v < 0 ? 0 : (v > 255 ? 255 : v);
            }
            byte[] out = new byte[n];
            for (int i = 0; i < n; i++) out[i] = (byte) map[y[i] & 0xFF];
            return out;
        } catch (Throwable t) {
            return null;
        }
    }

    /** v1.4.26 — PURE (probe-pinned): the nearest-neighbour 2:1 subsample
     *  of a luma plane (even rows/cols) — the big/blurry-code pass. */
    public static byte[] halfLuma(byte[] y, int width, int height) {
        try {
            if (y == null || width < 2 || height < 2 || y.length < width * height) return null;
            int hw = width / 2, hh = height / 2;
            byte[] out = new byte[hw * hh];
            for (int r = 0; r < hh; r++) {
                for (int c = 0; c < hw; c++) {
                    out[r * hw + c] = y[(2 * r) * width + (2 * c)];
                }
            }
            return out;
        } catch (Throwable t) {
            return null;
        }
    }

    /** v1.4.33 — PURE (probe-pinned): the 3x3 MAX filter (grayscale
     *  dilation) — every pixel becomes the brightest of its 3x3
     *  neighborhood. Isolated dark modules shrink; the light background
     *  grows over single-pixel speckle. The closing leg's first pass. */
    public static byte[] dilate3x3(byte[] y, int width, int height) {
        try {
            if (y == null || width <= 2 || height <= 2
                    || y.length < width * height) return null;
            byte[] out = new byte[width * height];
            for (int r = 0; r < height; r++) {
                int r0 = Math.max(0, r - 1), r2 = Math.min(height - 1, r + 1);
                for (int c = 0; c < width; c++) {
                    int c0 = Math.max(0, c - 1), c2 = Math.min(width - 1, c + 1);
                    int m = 0;
                    for (int rr = r0; rr <= r2; rr++) {
                        int base = rr * width;
                        for (int cc = c0; cc <= c2; cc++) {
                            int v = y[base + cc] & 0xFF;
                            if (v > m) m = v;
                        }
                    }
                    out[r * width + c] = (byte) m;
                }
            }
            return out;
        } catch (Throwable t) {
            return null;
        }
    }

    /** v1.4.33 — PURE (probe-pinned): the 3x3 MIN filter (grayscale
     *  erosion) — every pixel becomes the darkest of its 3x3 neighborhood.
     *  The closing leg's second pass (restores what the dilation grew). */
    private static byte[] erode3x3(byte[] y, int width, int height) {
        try {
            if (y == null || width <= 2 || height <= 2
                    || y.length < width * height) return null;
            byte[] out = new byte[width * height];
            for (int r = 0; r < height; r++) {
                int r0 = Math.max(0, r - 1), r2 = Math.min(height - 1, r + 1);
                for (int c = 0; c < width; c++) {
                    int c0 = Math.max(0, c - 1), c2 = Math.min(width - 1, c + 1);
                    int m = 255;
                    for (int rr = r0; rr <= r2; rr++) {
                        int base = rr * width;
                        for (int cc = c0; cc <= c2; cc++) {
                            int v = y[base + cc] & 0xFF;
                            if (v < m) m = v;
                        }
                    }
                    out[r * width + c] = (byte) m;
                }
            }
            return out;
        } catch (Throwable t) {
            return null;
        }
    }

    /** v1.4.33 — PURE (probe-pinned): the morphological CLOSING of a luma
     *  plane — dilate3x3 then erode3x3. Dark dot modules at ~50% duty
     *  merge into solid connected blobs the binarizers can segment; thin
     *  light gaps BETWEEN dots stay light (a closing never widens a dark
     *  structure past its dilation). The dot-closing leg's plane. */
    public static byte[] close3x3(byte[] y, int width, int height) {
        try {
            byte[] d = dilate3x3(y, width, height);
            if (d == null) return null;
            byte[] e = erode3x3(d, width, height);
            return e;
        } catch (Throwable t) {
            return null;
        }
    }

    /** v1.4.33 — PURE (probe-pinned): the MAX chroma spread of a chroma
     *  plane — the degeneracy check. A plane whose brightest chroma
     *  distance is under 8 carries no hue structure at all (a flat/gray
     *  scene): the chroma leg SKIPS it (the skip law — decoding a flat
     *  plane through four binarizer runs buys nothing). */
    public static int chromaMaxSpread(byte[] chroma) {
        try {
            if (chroma == null) return 0;
            int m = 0;
            for (byte b : chroma) {
                int v = b & 0xFF;
                if (v > m) m = v;
            }
            return m;
        } catch (Throwable t) {
            return 0;
        }
    }

    /** v1.4.35 — THE 5x5 MAX filter (grayscale dilation, 5-wide window)
     *  and the 5x5 closing below — the greenness plane's WIDER closing
     *  variant (the chess.com dot-grid corpse: the photo's dot modules
     *  carry a fine inner texture — a light module grid across each dot —
     *  that 3x3 closing cannot fully bridge; the 5x5 window spans the
     *  whole dot interior and seals the texture into solid blobs). */
    public static byte[] dilate5x5(byte[] y, int width, int height) {
        try {
            if (y == null || width <= 4 || height <= 4
                    || y.length < width * height) return null;
            byte[] out = new byte[width * height];
            for (int r = 0; r < height; r++) {
                int r0 = Math.max(0, r - 2), r2 = Math.min(height - 1, r + 2);
                for (int c = 0; c < width; c++) {
                    int c0 = Math.max(0, c - 2), c2 = Math.min(width - 1, c + 2);
                    int m = 0;
                    for (int rr = r0; rr <= r2; rr++) {
                        int base = rr * width;
                        for (int cc = c0; cc <= c2; cc++) {
                            int v = y[base + cc] & 0xFF;
                            if (v > m) m = v;
                        }
                    }
                    out[r * width + c] = (byte) m;
                }
            }
            return out;
        } catch (Throwable t) {
            return null;
        }
    }

    /** v1.4.35 — PURE: the 5x5 MIN filter (grayscale erosion, 5-wide
     *  window) — the wider closing's second pass. */
    private static byte[] erode5x5(byte[] y, int width, int height) {
        try {
            if (y == null || width <= 4 || height <= 4
                    || y.length < width * height) return null;
            byte[] out = new byte[width * height];
            for (int r = 0; r < height; r++) {
                int r0 = Math.max(0, r - 2), r2 = Math.min(height - 1, r + 2);
                for (int c = 0; c < width; c++) {
                    int c0 = Math.max(0, c - 2), c2 = Math.min(width - 1, c + 2);
                    int m = 255;
                    for (int rr = r0; rr <= r2; rr++) {
                        int base = rr * width;
                        for (int cc = c0; cc <= c2; cc++) {
                            int v = y[base + cc] & 0xFF;
                            if (v < m) m = v;
                        }
                    }
                    out[r * width + c] = (byte) m;
                }
            }
            return out;
        } catch (Throwable t) {
            return null;
        }
    }

    /** v1.4.35 — PURE (probe-pinned): the 5x5 morphological CLOSING of a
     *  plane — dilate5x5 then erode5x5. Same law as close3x3 with double
     *  the reach: a dot module 9px across at photo scale survives its
     *  interior texture under the 5x5 window where the 3x3 window only
     *  half-seals it. */
    public static byte[] close5x5(byte[] y, int width, int height) {
        try {
            byte[] d = dilate5x5(y, width, height);
            if (d == null) return null;
            return erode5x5(d, width, height);
        } catch (Throwable t) {
            return null;
        }
    }

    /**
     * v1.4.35 — THE GREENNESS PLANE, GALLERY (PURE, probe-pinned; the
     * chess.com corpse: a dot-module QR in green-on-white binarizes
     * badly on LUMA — green sits mid-luma, the anti-aliased dot edges
     * ride the binarizer's threshold, and the finder runs come out
     * speckled on every pre-1.4.35 leg). Per pixel the GREENNESS
     * G - max(R,B): a green module reads HIGH, white/black/gray
     * backgrounds read 0, warm hues read negative (clamped) — the dot
     * field isolates on the hue axis alone, no luma contamination. The
     * caller decodes through {@link #decodeGreenness} (the closing
     * variants + the dual-binarizer core + the scale legs).
     */
    public static byte[] greennessOfArgb(int[] px, int width, int height) {
        try {
            if (px == null || width <= 0 || height <= 0
                    || px.length < width * height) return null;
            int n = width * height;
            byte[] out = new byte[n];
            for (int i = 0; i < n; i++) {
                int p = px[i];
                int red = p & 0xFF, grn = (p >> 8) & 0xFF, blu = (p >> 16) & 0xFF;
                int rb = red > blu ? red : blu;
                int g = grn - rb;
                out[i] = (byte) (g < 0 ? 0 : (g > 255 ? 255 : g));
            }
            return out;
        } catch (Throwable t) {
            return null;
        }
    }

    /**
     * v1.4.35 — THE GREENNESS PLANE, LIVE (PURE, probe-pinned): the same
     * isolation from the de-strided half-resolution U/V planes. BT.601:
     * green's chroma sits at (U,V) = (44, 21)-ish — BOTH channels swing
     * DOWN from 128 — so (128-U)+(128-V) peaks on green while neutral
     * pixels read ~0. GATED BY Y: the luma at the plane pixel's source
     * (the even row/col of the full-res Y plane) must exceed 40 — a dark
     * sensor shadow reads chroma noise that is not a green module; the
     * gate zeroes it (and zeroes true black, which is never the dot
     * color). y == null skips the gate (a caller without the Y plane).
     */
    public static byte[] greennessOfUv(byte[] u, byte[] v, byte[] y,
            int yw, int yh, int cw, int ch) {
        try {
            if (u == null || v == null || cw <= 0 || ch <= 0
                    || u.length < cw * ch || v.length < cw * ch) return null;
            int n = cw * ch;
            byte[] out = new byte[n];
            for (int r = 0; r < ch; r++) {
                int yrow = y == null ? -1 : Math.min(2 * r, yh - 1);
                for (int c = 0; c < cw; c++) {
                    int idx = r * cw + c;
                    if (y != null) {
                        int ycol = Math.min(2 * c, yw - 1);
                        if ((y[yrow * yw + ycol] & 0xFF) <= 40) {
                            out[idx] = 0;
                            continue;
                        }
                    }
                    int du = 128 - (u[idx] & 0xFF);
                    int dv = 128 - (v[idx] & 0xFF);
                    int s = du + dv;
                    out[idx] = (byte) (s < 0 ? 0 : (s > 255 ? 255 : s));
                }
            }
            return out;
        } catch (Throwable t) {
            return null;
        }
    }

    /**
     * v1.4.35 — decode a GREENNESS plane: the degenerate skip (max spread
     * under 8 = no hue structure — the same skip law decodeChroma rides),
     * then the morphology legs through the dual-binarizer core (each leg
     * tries plain AND invert — the dots are BRIGHT on the greenness
     * plane's dark field):
     *  (a) full-scale DILATE3x3 — THE MEASURED WINNER (the chess.com
     *      field photo): dot modules at ~40% duty cycle sample as gaps —
     *      the detector finds the finders but the decoder checksum-fails
     *      on the thin dots. One dilation GROWS each dot into its module
     *      cell (the dot-class sampler law, the same shape the live
     *      dot-closing leg rides dilate-only since v1.4.33);
     *  (b) full-scale DILATE5x5 — bigger dots (softer/blurrier photos;
     *      reads best at the higher binarizer threshold the wide window
     *      implies);
     *  (c) full-scale close3x3 — the textured-dot variant (dots with a
     *      fine inner grid seal without growing);
     *  (d) full-scale close5x5 — the wider seal;
     *  (e) half-scale dilate3x3 — the ZXing half-scale recommendation on
     *      top of the isolation.
     * Failure path only — the budget law: the caller reaches here after
     * the luma + chroma legs failed.
     */
    public static String decodeGreenness(byte[] g, int width, int height) {
        try {
            if (g == null || width <= 0 || height <= 0
                    || g.length < width * height) return null;
            if (chromaMaxSpread(g) < 8) return null;   // the degenerate skip
            String r = decodeClosed(dilate3x3(g, width, height), width, height);
            if (r != null) return r;
            r = decodeClosed(dilate5x5(g, width, height), width, height);
            if (r != null) return r;
            r = decodeClosed(close3x3(g, width, height), width, height);
            if (r != null) return r;
            r = decodeClosed(close5x5(g, width, height), width, height);
            if (r != null) return r;
            int hw = width / 2, hh = height / 2;
            if (hw >= 64 && hh >= 64) {
                byte[] hs = halfLuma(g, width, height);
                if (hs != null) {
                    r = decodeClosed(dilate3x3(hs, hw, hh), hw, hh);
                    if (r != null) return r;
                }
            }
            return null;
        } catch (Throwable t) {
            return null;
        }
    }

    /**
     * v1.4.32 — THE CHROMA-SPREAD PLANE (PURE, probe-pinned; the
     * colour-on-colour corpse: the live path decoded ONLY the Y plane, so
     * modules with EQUAL luma but different hue — blue-on-green — were
     * literally invisible to every binarizer). Builds |U-128| + |V-128|
     * per pixel from tight, already-de-strided half-resolution U/V planes
     * (YUV420 chroma is natively subsampled 2): two hues of equal luma
     * separate on chroma distance even when luma cannot see them. Returns
     * null on a degenerate pair. The caller decodes the result through
     * {@link #decodeChroma} — the FINAL leg of the luma ladder (plain +
     * invert, dual-binarizer), reached only after plain+invert+stretch+
     * half all fail (the runtime-budget law: the U/V extraction and this
     * plane run ONLY on that failure leg, keeping the 4 fps budget).
     */
    public static byte[] chromaOf(byte[] u, byte[] v, int cw, int ch) {
        try {
            if (u == null || v == null || cw <= 0 || ch <= 0
                    || u.length < cw * ch || v.length < cw * ch) return null;
            int n = cw * ch;
            byte[] out = new byte[n];
            for (int i = 0; i < n; i++) {
                int du = (u[i] & 0xFF) - 128;
                int dv = (v[i] & 0xFF) - 128;
                int s = Math.abs(du) + Math.abs(dv);
                out[i] = (byte) (s > 255 ? 255 : s);
            }
            return out;
        } catch (Throwable t) {
            return null;
        }
    }

    /**
     * v1.4.32 — decode the CHROMA-SPREAD plane (the luma ladder's final
     * leg): plain + invert through the dual-binarizer core. PURE w.r.t.
     * the plane (no extraction here — the caller owns when U/V leave the
     * camera frame).
     * v1.4.33 — THE DEGENERATE SKIP: a chroma plane whose max spread is
     * under 8 is hue-FLAT (a gray/monochrome scene — every |U-128|+|V-128|
     * read noise-level) — decodeChroma returns null without spending the
     * four binarizer runs; the ladder moves on (to the closing leg).
     */
    public static String decodeChroma(byte[] chroma, int cw, int ch) {
        if (chroma == null || cw <= 0 || ch <= 0 || chroma.length < cw * ch) return null;
        if (chromaMaxSpread(chroma) < 8) return null;   // the degenerate skip
        return decodeLuma2(chroma, cw, ch);
    }

    /**
     * v1.4.32 — PURE (probe-pinned): the chroma-spread plane of an ARGB
     * int[] buffer at HALF resolution (nearest-neighbour 2:1 subsample) —
     * the gallery leg. Per pixel the BT.601 chroma spread
     * |U-128| + |V-128| (U = (-169R - 331G + 500B)/1000 + 128,
     * V = (500R - 419G - 81B)/1000 + 128) — the same measure the live
     * YUV planes ride, derived from the RGB triple when no real U/V plane
     * exists. Output dims: ceil(w/2) x ceil(h/2).
     */
    public static byte[] chromaOfArgb(int[] px, int width, int height) {
        try {
            if (px == null || width <= 0 || height <= 0
                    || px.length < width * height) return null;
            int cw = (width + 1) / 2, ch = (height + 1) / 2;
            byte[] out = new byte[cw * ch];
            for (int r = 0; r < ch; r++) {
                int sr = Math.min(2 * r, height - 1);
                for (int c = 0; c < cw; c++) {
                    int sc = Math.min(2 * c, width - 1);
                    int p = px[sr * width + sc];
                    int red = p & 0xFF, grn = (p >> 8) & 0xFF, blu = (p >> 16) & 0xFF;
                    int du = (-169 * red - 331 * grn + 500 * blu) / 1000;
                    int dv = (500 * red - 419 * grn - 81 * blu) / 1000;
                    int s = Math.abs(du) + Math.abs(dv);
                    out[r * cw + c] = (byte) (s > 255 ? 255 : s);
                }
            }
            return out;
        } catch (Throwable t) {
            return null;
        }
    }

    /**
     * v1.4.27 — THE ARGB MULTI-PASS (the photo-from-device corpse): the
     * gallery path's decode used to be the plain two-attempt ARGB call on
     * one 2000px downsample — a stylized / low-contrast QR inside a large
     * photo never survived it. This is the SAME robust ladder the camera
     * rides, lifted to ARGB pixels: (1) the plain + inverted RGB pass,
     * then (2) the LUMINANCE ladder on the BT.601 plane — plain + inverted,
     * the 2/98 percentile CONTRAST STRETCH (each with its inverted retry)
     * and the HALF-SCALE pass (the stylized-code kit, probe-pinned in
     * scripts/test_v1426.py).
     */
    public static String decodeMulti(int[] pixels, int width, int height) {
        String r = decode(pixels, width, height);
        if (r != null) return r;
        byte[] fullLuma = null;
        try {
            byte[] y = lumaOf(pixels, width, height);
            fullLuma = y;
            r = decodeLuma(y, width, height);
            if (r != null) return r;
        } catch (Throwable ignored) {}
        // v1.4.32 — THE CHROMA LEG (the gallery colour-on-colour corpse):
        // after the ARGB pair and the full luma ladder both fail, the
        // half-resolution chroma-spread plane gets its plain+invert,
        // dual-binarizer pass at the same scale the caller handed over.
        // v1.4.33 — the leg SKIPS a degenerate plane (max spread < 8 —
        // decodeChroma refuses flat hue) instead of spending its runs.
        try {
            byte[] chroma = chromaOfArgb(pixels, width, height);
            if (chroma != null) {
                r = decodeChroma(chroma, (width + 1) / 2, (height + 1) / 2);
                if (r != null) return r;
            }
        } catch (Throwable ignored) {}
        // v1.4.33 — THE FINAL CLOSING LEG (after the chroma leg, per the
        // dot-closing law): the chroma plane said "no hue structure" (or
        // simply missed) — the last geometry is the HALF-scale closed
        // luma plane: closing merges the dots AND the half-scale
        // sharpens module edges, the pair that cracks chess.com-style
        // dot grids at photo resolution. Rides the failure path only.
        // v1.4.34 — the leg grew the QUARTER-scale closed pass (the
        // dense-dot class blurs through full AND half; the quarter plane
        // is the final geometry that still carries the finder runs).
        try {
            int hw = width / 2, hh = height / 2;
            if (fullLuma != null && hw >= 64 && hh >= 64) {
                byte[] hs = halfLuma(fullLuma, width, height);
                if (hs != null) {
                    byte[] cl = close3x3(hs, hw, hh);
                    if (cl != null) {
                        r = decodeLuma2(cl, hw, hh);
                        if (r != null) return r;
                    }
                    int qw = hw / 2, qh = hh / 2;
                    if (qw >= 64 && qh >= 64) {
                        byte[] qs = halfLuma(hs, hw, hh);
                        if (qs != null) {
                            byte[] cl2 = close3x3(qs, qw, qh);
                            if (cl2 != null) {
                                r = decodeLuma2(cl2, qw, qh);
                                if (r != null) return r;
                            }
                        }
                    }
                }
            }
        } catch (Throwable ignored) {}
        // v1.4.35 — THE GREENNESS LEG (the chess.com corpse, the FINAL
        // geometry): the dot-module green-on-white code mis-bins on LUMA
        // (green sits mid-luma; the anti-aliased dot edges + the dots'
        // fine inner texture speckle the finder runs on every luma leg
        // above). The greenness plane G - max(R,B) isolates the dot field
        // on the HUE axis alone; the closing variants (3x3 AND 5x5) seal
        // the dot texture, and the full AND half scales carry the finder
        // runs. Failure path only (the budget law): one ARGB pass to
        // build the plane, then decodeGreenness's four closing legs.
        try {
            byte[] green = greennessOfArgb(pixels, width, height);
            if (green != null) {
                r = decodeGreenness(green, width, height);
                if (r != null) return r;
            }
        } catch (Throwable ignored) {}
        return null;
    }

    /** v1.4.27 — PURE (probe-pinned): the BT.601 luma plane of an ARGB
     *  int[] buffer (the exact formula the stretch/half passes ride). */
    public static byte[] lumaOf(int[] pixels, int width, int height) {
        if (pixels == null || width <= 0 || height <= 0
                || pixels.length < width * height) return null;
        byte[] y = new byte[width * height];
        for (int i = 0; i < width * height; i++) {
            int p = pixels[i];
            y[i] = (byte) ((299 * (p & 0xFF) + 587 * ((p >> 8) & 0xFF)
                    + 114 * ((p >> 16) & 0xFF)) / 1000);
        }
        return y;
    }

    /**
     * v1.4.27 — PURE (probe-pinned): rotate a luma plane 90 degrees
     * CLOCKWISE (the source's bottom-left becomes the destination's
     * top-left). dst(x', y') = src(x = y', y = H-1-x'): w x h -> h x w.
     * The belt-and-braces pass for a photo whose code was scanned sideways
     * (ZXing infers orientation from the finder patterns, but a
     * stretched/exif-flipped photo can still lose them; the cheap
     * rotations cost nothing on a one-shot decode).
     */
    public static byte[] rotate90Luma(byte[] y, int width, int height) {
        if (y == null || width <= 0 || height <= 0 || y.length < width * height) return null;
        int dw = height;                  // the rotated plane is h wide...
        int dh = width;                   // ...and w high
        byte[] out = new byte[dw * dh];
        for (int r = 0; r < height; r++) {
            for (int c = 0; c < width; c++) {
                // src(row r, col c) -> dst(x' = c, y' = H-1-r)
                out[c * dw + (height - 1 - r)] = y[r * width + c];
            }
        }
        return out;
    }

    // ------------------------------------------------- v1.4.37
    // THE UPRIGHT CROP + THE LIVE PLANE (P1/P2): CameraX's ImageAnalysis
    // supplies truthful rotationDegrees per frame; the live path rotates
    // upright AND crops to the viewfinder in ONE pass — the decoder never
    // touches the full 1.9 MP frame again. PURE (gate-compiled): no
    // Android imports, the real numbers the app runs.

    /** a tight byte plane + its dims (the rotate/crop output). */
    public static final class Plane {
        public final byte[] data;
        public final int w, h;
        public Plane(byte[] d, int w, int h) {
            this.data = d; this.w = w; this.h = h;
        }
    }

    /** v1.4.37 — PURE (gate-compiled): rotate a byte plane by rotDeg
     *  CLOCKWISE (the CameraX rotationDegrees convention — the angle that
     *  makes the frame upright) and crop the upright window (l,t,r,b —
     *  right/bottom EXCLUSIVE, upright coords, clamped) in ONE pass: for
     *  each output pixel the source index derives directly, so the full
     *  frame is never materialized. rotDeg 0/90/180/270; any other value
     *  reads as 0. Returns null on degenerate input. The mapping law:
     *   0   : upright = sensor (crop only)
     *   90  : upright(x', y') = sensor(y, W-1-x)   (upright W'=h, H'=w)
     *   180 : upright(x', y') = sensor(W-1-x, H-1-y)
     *   270 : upright(x', y') = sensor(H... see code) — the CCW twin.
     *  Gate-pinned by scripts/test_v1437.py section C (every quarter-turn
     *  x the crop-window math against hand-built planes). */
    public static Plane rotateCropY(byte[] y, int w, int h, int rotDeg,
            int l, int t, int r, int b) {
        try {
            if (y == null || w <= 0 || h <= 0 || y.length < w * h) return null;
            int rot = ((rotDeg % 360) + 360) % 360;
            int upW = (rot == 90 || rot == 270) ? h : w;
            int upH = (rot == 90 || rot == 270) ? w : h;
            if (l < 0) l = 0;
            if (t < 0) t = 0;
            if (r > upW) r = upW;
            if (b > upH) b = upH;
            if (r - l < 1 || b - t < 1) return null;
            int cw = r - l, chh = b - t;
            byte[] out = new byte[cw * chh];
            switch (rot) {
                case 90:
                    // THE CW QUARTER-TURN (the CameraX rotationDegrees
                    // convention): the old top row -> the new right
                    // column; the old left column -> the new top row.
                    //   new(x', y') = old(srcX = y', srcY = h-1-x')
                    for (int oy = 0; oy < chh; oy++) {
                        int upY = t + oy;          // y'
                        int srcX = upY;            // srcX = y'
                        int orow = oy * cw;
                        for (int ox = 0; ox < cw; ox++) {
                            int upX = l + ox;      // x'
                            int srcY = h - 1 - upX;
                            out[orow + ox] = y[srcY * w + srcX];
                        }
                    }
                    break;
                case 180:
                    for (int oy = 0; oy < chh; oy++) {
                        int upY = t + oy;
                        int srcY = h - 1 - upY;
                        int orow = oy * cw;
                        for (int ox = 0; ox < cw; ox++) {
                            int upX = l + ox;
                            out[orow + ox] = y[srcY * w + (w - 1 - upX)];
                        }
                    }
                    break;
                case 270:
                    // THE CCW TWIN (270 CW):
                    //   new(x', y') = old(srcX = w-1-y', srcY = x')
                    for (int oy = 0; oy < chh; oy++) {
                        int upY = t + oy;          // y'
                        int srcX = w - 1 - upY;
                        int orow = oy * cw;
                        for (int ox = 0; ox < cw; ox++) {
                            int upX = l + ox;      // x'
                            int srcY = upX;
                            out[orow + ox] = y[srcY * w + srcX];
                        }
                    }
                    break;
                default:
                    for (int oy = 0; oy < chh; oy++) {
                        int srcY = t + oy;
                        int orow = oy * cw;
                        System.arraycopy(y, srcY * w + l, out, orow, cw);
                    }
                    break;
            }
            return new Plane(out, cw, chh);
        } catch (Throwable th) {
            return null;
        }
    }

    /** v1.4.37 — PURE (gate-compiled): the 2x2 MEAN downsample of a chroma
     *  plane (the greenness half-res attempt's input — the live crop's
     *  U/V planes halve before the greenness morphology runs). Averaging
     *  (not sampling) keeps the soft dot chroma: a sampled half plane can
     *  land on a dot's quiet zone and lose the module. Returns dims
     *  ceil(w/2) x ceil(h/2). Null on degenerate input. */
    public static byte[] halfChroma(byte[] c, int w, int h) {
        try {
            if (c == null || w <= 0 || h <= 0 || c.length < w * h) return null;
            int hw = (w + 1) / 2, hh = (h + 1) / 2;
            byte[] out = new byte[hw * hh];
            for (int r = 0; r < hh; r++) {
                int r0 = 2 * r, r1 = Math.min(r0 + 1, h - 1);
                for (int c2 = 0; c2 < hw; c2++) {
                    int c0 = 2 * c2, c1 = Math.min(c0 + 1, w - 1);
                    int s = (c[r0 * w + c0] & 0xFF) + (c[r0 * w + c1] & 0xFF)
                            + (c[r1 * w + c0] & 0xFF) + (c[r1 * w + c1] & 0xFF);
                    out[r * hw + c2] = (byte) (s / 4);
                }
            }
            return out;
        } catch (Throwable t) {
            return null;
        }
    }

    /** v1.4.37 — PURE (gate-compiled): THE GREENNESS STATS (the P2d diag —
     *  the field's floor-tuning evidence, no more guessing): over a
     *  greenness plane,
     *   max    — the plane's peak (the code's ceiling);
     *   p99out — the 99th percentile of the pixels OUTSIDE the dot band
     *            (the glare/exposure ceiling the floor must clear);
     *   band   — the dot-band pixel count at the current floor
     *            (floor <= v < floor*2 — the modules' home);
     *   floor  — THE FLOOR LAW: max(8, 5/12 of the plane max) — the
     *            5/12 window the live leg's dot band reads against,
     *            scaled to the plane max (an exposure shift moves the
     *            band with the scene instead of a fixed constant).
     *  Returns {max, p99out, band, floor}; null on degenerate input. */
    public static long[] greenStats(byte[] g, int w, int h) {
        try {
            if (g == null || w <= 0 || h <= 0 || g.length < w * h) return null;
            int n = w * h;
            int max = 0;
            for (int i = 0; i < n; i++) {
                int v = g[i] & 0xFF;
                if (v > max) max = v;
            }
            int floor = Math.max(8, max * 5 / 12);
            int band = 0;
            int[] hist = new int[256];
            for (int i = 0; i < n; i++) {
                int v = g[i] & 0xFF;
                hist[v]++;
                if (v >= floor && v < floor * 2) band++;
            }
            long outside = n - band;
            int p99out = 0;
            if (outside > 0) {
                long target = (outside * 99 + 99) / 100;
                long acc = 0;
                for (int v = 255; v >= 0; v--) {
                    if (v >= floor && v < floor * 2) continue;
                    acc += hist[v];
                    if (acc >= target) { p99out = v; break; }
                }
            }
            return new long[]{max, p99out, band, floor};
        } catch (Throwable t) {
            return null;
        }
    }


    /**
     * v1.4.27 — PURE (probe-pinned): a sub-rectangle crop of an ARGB buffer
     * (l, t, r, b — right/bottom EXCLUSIVE, clamped to the source). Null
     * on a degenerate window.
     */
    public static int[] cropArgb(int[] px, int w, int h, int l, int t, int r, int b) {
        if (px == null || w <= 0 || h <= 0) return null;
        if (l < 0) l = 0;
        if (t < 0) t = 0;
        if (r > w) r = w;
        if (b > h) b = h;
        if (r - l < 8 || b - t < 8) return null;
        int cw = r - l, ch = b - t;
        int[] out = new int[cw * ch];
        for (int row = 0; row < ch; row++) {
            System.arraycopy(px, (t + row) * w + l, out, row * cw, cw);
        }
        return out;
    }

    /**
     * v1.4.27 — THE ROBUST PHOTO LADDER (the "photo-from-device not
     * detected" corpse): the camera's full kit on a picked photo, at the
     * scale the caller hands over (the gallery path tries FULL resolution
     * first, then progressive downscales). The ladder, in order:
     *  (1) the whole image through [decodeMulti] (plain + inverted ARGB,
     *      then the luma stretch/half passes);
     *  (2) the 90/180/270 rotations of the luma plane through the
     *      two-attempt core (belt-and-braces for a sideways scan);
     *  (3) CENTER-CROPS at this scale — a QR occupying only part of a
     *      photo keeps its module pixels only inside a crop: the center
     *      70% window, then the four 50% quadrant windows, each through
     *      [decodeMulti]. Every pass is bounded and failure moves on.
     */
    public static String decodeRobust(int[] pixels, int width, int height) {
        if (pixels == null || width <= 0 || height <= 0) return null;
        try {
            String r = decodeMulti(pixels, width, height);
            if (r != null) return r;
        } catch (Throwable ignored) {}
        // (2) the rotations (two-attempt core each — the finder patterns
        // usually self-orient; this is the cheap belt-and-braces pass)
        try {
            byte[] y0 = lumaOf(pixels, width, height);
            if (y0 != null) {
                byte[] y90 = rotate90Luma(y0, width, height);
                if (y90 != null) {
                    int w90 = height, h90 = width;
                    String r = decodeLuma2(y90, w90, h90);
                    if (r != null) return r;
                    byte[] y180 = rotate90Luma(y90, w90, h90);
                    if (y180 != null) {
                        r = decodeLuma2(y180, width, height);
                        if (r != null) return r;
                        byte[] y270 = rotate90Luma(y180, width, height);
                        if (y270 != null) {
                            r = decodeLuma2(y270, w90, h90);
                            if (r != null) return r;
                        }
                    }
                }
            }
        } catch (Throwable ignored) {}
        // (3) the CROPS: a QR occupying part of a photo keeps its module
        // pixels only inside a crop, and HybridBinarizer's block grid is
        // geometry-sensitive — so the ladder spans TWO granularities: the
        // 80% center window + the four ~55% quadrant windows, then the
        // five thirds (four corners + center, 1/3 x 1/3 each — a code
        // a quarter of the frame sits tight inside one of them). Each
        // through [decodeMulti]. Every pass is bounded and failure moves on.
        try {
            int m10 = width / 10;
            int v10 = height / 10;
            int w3 = width / 3, h3 = height / 3;
            int[][] wins = {
                    {m10, v10, width - m10, height - v10},          // center 80%x80%
                    {0, 0, width / 2 + m10, height / 2 + v10},     // top-left
                    {width / 2 - m10, 0, width, height / 2 + v10},  // top-right
                    {0, height / 2 - v10, width / 2 + m10, height},// bottom-left
                    {width / 2 - m10, height / 2 - v10, width, height}, // bottom-right
                    {0, 0, w3, h3},                                 // the tight thirds
                    {2 * w3, 0, width, h3},
                    {0, 2 * h3, w3, height},
                    {2 * w3, 2 * h3, width, height},
                    {w3, h3, 2 * w3, 2 * h3}
            };
            for (int[] win : wins) {
                int[] crop = cropArgb(pixels, width, height, win[0], win[1], win[2], win[3]);
                if (crop == null) continue;
                String r = decodeMulti(crop, win[2] - win[0], win[3] - win[1]);
                if (r != null) return r;
            }
        } catch (Throwable ignored) {}
        return null;
    }

    // ------------------------------------------------- v1.4.36
    // THE LIVE LEG PLAN (the chess.com-slow corpse): the greenness leg ran
    // only AFTER the whole luma ladder + the chroma leg + the half-dilate
    // leg on EVERY 1600x1200 frame — a colored dot code paid six losing
    // legs before its winning leg, at 4 fps, while the user held the phone.

    public static final int LEG_PLAIN = 0;          // plain + invert, dual binarizer
    public static final int LEG_STRETCH = 1;        // the 2/98 contrast stretch
    public static final int LEG_HALF = 2;           // the half-scale plane
    public static final int LEG_CLOSE_FULL = 3;     // full-res close3x3
    public static final int LEG_QUARTER = 4;        // the quarter-scale closing leg
    public static final int LEG_CHROMA = 5;         // the chroma-spread plane
    public static final int LEG_HALF_DILATE = 6;    // half + dilate3x3
    public static final int LEG_GREEN = 7;          // the greenness plane
    // v1.4.37 (P2b) — THE HALF-RES GREENNESS ATTEMPT: the same greenness
    // leg on the HALF-scale planes — the morphology (floor skip + the
    // dilate/close kit) runs on 1/4 the pixels first; the full-res green
    // leg rides only as the second attempt. The dot modules' chroma
    // survives the 2x2 mean (halfChroma), and the floor skip reads the
    // half plane's OWN max — the law scales to the plane it measures
    // (the exposure shift moves the band with the scene).
    public static final int LEG_GREEN_HALF = 8;     // the half-scale greenness plane
    public static final int LEG_COUNT = 9;

    public static String legName(int leg) {
        switch (leg) {
            case LEG_PLAIN: return "plain";
            case LEG_STRETCH: return "stretch";
            case LEG_HALF: return "half";
            case LEG_CLOSE_FULL: return "close-full";
            case LEG_QUARTER: return "quarter";
            case LEG_CHROMA: return "chroma";
            case LEG_HALF_DILATE: return "half-dilate";
            case LEG_GREEN: return "green";
            case LEG_GREEN_HALF: return "green-half";
            default: return "?";
        }
    }

    /** THE SESSION LEG MEMORY: the last leg that WON rides FIRST on the
     *  next frame. The corpse: chess.com's winning leg (greenness) ran
     *  LAST on every frame — a session of misses paid the full ladder
     *  per frame. Memory-first costs a cheap skip on frames the memory
     *  leg cannot serve (a gray scene's greenness plane reads spread<8
     *  and the degenerate skip exits before any morphology). Reset per
     *  scanner session (openCamera calls resetLiveLegMemory). */
    public static volatile int lastWinningLeg = -1;

    public static void resetLiveLegMemory() { lastWinningLeg = -1; }

    /** per-frame diag: the EXECUTED plan (in order) + the per-leg ms. */
    public static volatile int[] lastPlan = new int[0];
    public static volatile long[] lastLegMs = new long[0];

    /** the U/V plane source — LAZY by the budget law: the de-stride
     *  extraction rides the first U/V-dependent leg only, never the
     *  plain frames that exit on leg one. The implementation reuses the
     *  caller's cached buffers (the plane-reuse law). */
    public interface UvSource {
        byte[] u();
        byte[] v();
        int cw();
        int ch();
    }

    /** THE LIVE FRAME DECODE (the v1.4.36 live entry): the whole leg kit of
     *  the v1.4.35 onFrame path, orchestrated:
     *   1. the SESSION MEMORY leg first (the last winner rides first);
     *   2. plain + invert (the budget law: most frames exit here);
     *   3. THE SPREAD BRANCH — the one U/V extraction point; a chroma
     *      spread >= 8 says COLORED CODE and the plan JUMPS STRAIGHT to the
     *      greenness leg, skipping the full-res closing and quarter legs on
     *      colored frames (morphology on the luma plane cannot help a code
     *      its luma cannot separate); a gray scene keeps the classic order
     *      with greenness last.
     * Every leg is timed (the per-leg ms diag); the winner feeds the
     * session memory. Same geometry per leg as the v1.4.35 legs — the
     * committed real-photo fixtures decode identically. */
    public static String decodeLiveFrame(byte[] y, int w, int h, UvSource uv) {
        return decodeLiveFrame(y, w, h, uv, lastWinningLeg);
    }

    public static String decodeLiveFrame(byte[] y, int w, int h, UvSource uv,
            int lastWinner) {
        if (y == null || w <= 0 || h <= 0 || y.length < w * h) return null;
        int[] plan = new int[LEG_COUNT + 1];
        long[] ms = new long[LEG_COUNT + 1];
        int n = 0;
        String hit = null;
        int winner = -1;
        // v1.4.37-beta4 (P8) — the per-frame budget state
        long usedMs = 0;
        int skipped = 0;
        String skipReason = "";
        try {
            // 1. the SESSION MEMORY leg rides FIRST (the user law: the last
            //    winning leg opens the next frame's plan). A U/V-dependent
            //    memory leg needs the planes — the LAZY source pays the
            //    extraction once here; a plain-winning session never set
            //    the memory and the extraction stays deferred to the
            //    spread branch (the budget law holds on the common path).
            byte[][] planes = null;
            if (lastWinner > LEG_PLAIN && lastWinner < LEG_COUNT) {
                planes = new byte[][]{null, null};
                try {
                    if (uv != null) {
                        planes[0] = uv.u();
                        planes[1] = uv.v();
                    }
                } catch (Throwable ignored) {
                    planes = null;
                }
                long t0 = System.nanoTime();
                hit = runLiveLeg(lastWinner, y, w, h, uv, planes);
                long t1 = System.nanoTime();
                plan[n] = lastWinner;
                ms[n] = (t1 - t0) / 1000000;
                usedMs += ms[n];
                n++;
                if (hit != null) winner = lastWinner;
            }
            // 2. plain + invert (cheap)
            if (hit == null) {
                long t0 = System.nanoTime();
                hit = decodeClosed(y, w, h);
                long t1 = System.nanoTime();
                plan[n] = LEG_PLAIN;
                ms[n] = (t1 - t0) / 1000000;
                usedMs += ms[n];
                lastLegCost[LEG_PLAIN] = ms[n];
                n++;
                if (hit != null) winner = LEG_PLAIN;
            }
            // 3. the ONE U/V extraction point + the spread branch
            byte[] u = null, v = null;
            int cw = 0, ch = 0;
            try {
                if (uv != null && hit == null) {
                    if (planes != null && planes[0] != null) {
                        u = planes[0];
                        v = planes[1];
                    } else {
                        u = uv.u();
                        v = uv.v();
                    }
                    cw = uv.cw();
                    ch = uv.ch();
                }
            } catch (Throwable ignored) {
                u = null;
                v = null;
            }
            byte[] chroma = (u != null && v != null && cw > 0 && ch > 0)
                    ? chromaOf(u, v, cw, ch) : null;
            boolean colored = chroma != null && chromaMaxSpread(chroma) >= 8;
            if (hit == null) {
                // v1.4.37-beta4 (P8) — THE CHEAP PLAN (every frame): the
                // legs the budget law runs on every miss — half-res
                // morphology, the stretch, the half plane, the half-res
                // greenness. The full-res closing/quarter legs and the
                // full greenness ride the CADENCED walk below.
                int[] cheap = colored
                        ? new int[]{LEG_GREEN_HALF, LEG_STRETCH, LEG_HALF}
                        : new int[]{LEG_STRETCH, LEG_HALF, LEG_GREEN_HALF};
                for (int leg : cheap) {
                    if (hit != null) break;
                    long t0 = System.nanoTime();
                    hit = runLiveLeg(leg, y, w, h, uv, new byte[][]{u, v});
                    long t1 = System.nanoTime();
                    plan[n] = leg;
                    ms[n] = (t1 - t0) / 1000000;
                    usedMs += ms[n];
                    if (n < lastLegCost.length) lastLegCost[leg] = ms[n];
                    n++;
                    if (hit != null) winner = leg;
                }
                // 4. THE EXPENSIVE WALK (the cadence + the scene signature
                //    + the budget — the fps two-strikes mechanism): the
                //    walk frames are the 4th miss (or a scene change); a
                //    frame whose cheap plan already spent the budget
                //    defers to the next cadence frame.
                if (hit == null) {
                    missStreak++;
                    int sig = sceneSignature(y, w, h);
                    boolean sceneChanged = lastWalkSig != Integer.MIN_VALUE
                            && sig != lastWalkSig;
                    boolean due = com.bolt.browser.util.MissPlanBudget.walkDue(
                            usedMs, com.bolt.browser.util.MissPlanBudget.WALK_CADENCE,
                            missStreak, sceneChanged);
                    if (!due) {
                        skipped++;
                        skipReason = usedMs >= com.bolt.browser.util
                                .MissPlanBudget.BUDGET_MS ? "budget" : "walk-cadence";
                    } else {
                        missStreak = 0;
                        lastWalkSig = sig;
                        int[] walk = colored
                                ? new int[]{LEG_CHROMA, LEG_HALF_DILATE, LEG_GREEN}
                                : new int[]{LEG_CLOSE_FULL, LEG_QUARTER,
                                        LEG_CHROMA, LEG_HALF_DILATE, LEG_GREEN};
                        for (int leg : walk) {
                            if (hit != null) break;
                            if (usedMs > com.bolt.browser.util
                                    .MissPlanBudget.WALK_CAP_MS) {
                                skipped++;
                                skipReason = "walk-cap";
                                break;
                            }
                            long t0 = System.nanoTime();
                            hit = runLiveLeg(leg, y, w, h, uv, new byte[][]{u, v});
                            long t1 = System.nanoTime();
                            plan[n] = leg;
                            ms[n] = (t1 - t0) / 1000000;
                            usedMs += ms[n];
                            if (n < lastLegCost.length) lastLegCost[leg] = ms[n];
                            n++;
                            if (hit != null) {
                                winner = leg;
                                lastWalkWinner = leg;   // the miss-memory
                            }
                        }
                    }
                }
            }
        } catch (Throwable t) {
            hit = null;
        }
        lastPlan = java.util.Arrays.copyOf(plan, n);
        lastLegMs = java.util.Arrays.copyOf(ms, n);
        lastBudgetUsedMs = usedMs;
        lastSkipCount = skipped;
        lastSkipReason = skipReason;
        lastFrameHit = hit != null && !hit.trim().isEmpty();
        if (!lastFrameHit) missStreakOut = missStreak;
        if (hit != null && !hit.trim().isEmpty() && winner >= 0) {
            lastWinningLeg = winner;
            return hit;
        }
        return (hit != null && !hit.trim().isEmpty()) ? hit : null;
    }

    // -------------- v1.4.37-beta4 (P8) the budget state (the diag reads) --------------
    /** misses since the last walked frame (the cadence counter). */
    static int missStreak = 0;
    /** the last walked frame's cheap scene signature (Integer.MIN_VALUE
     *  = no walk yet — the first miss always walks). */
    static int lastWalkSig = Integer.MIN_VALUE;
    /** the last walk's winning leg (the miss-memory — it rides the next
     *  frame's session memory through lastWinningLeg too). */
    static int lastWalkWinner = -1;
    /** the adaptive per-leg cost memory (the budget's estimate leg). */
    static final long[] lastLegCost = new long[16];
    /** the last frame's budget rows (the qr legs diag reads them). */
    public static volatile long lastBudgetUsedMs = 0;
    public static volatile int lastSkipCount = 0;
    public static volatile String lastSkipReason = "";
    public static volatile boolean lastFrameHit = false;
    public static volatile int missStreakOut = 0;

    /** the cheap scene signature: a stride-sampled mean per QUARTER,
     *  quantized to 16 luma buckets each (~4k samples, sub-ms). A
     *  changed signature forces the expensive walk immediately (a new
     *  scene can hold the code the cheap plan cannot see). */
    static int sceneSignature(byte[] y, int w, int h) {
        try {
            int q0 = 0, q1 = 0, q2 = 0, q3 = 0, n0 = 0, n1 = 0, n2 = 0, n3 = 0;
            int halfW = w >> 1, halfH = h >> 1;
            for (int py = 0; py < h; py += 61) {
                int row = py * w;
                boolean top = py < halfH;
                for (int px = (py % 2) * 31; px < w; px += 62) {
                    int lum = (y[row + px] & 0xFF) >> 4;   // 16 buckets
                    if (top) {
                        if (px < halfW) { q0 += lum; n0++; }
                        else { q1 += lum; n1++; }
                    } else {
                        if (px < halfW) { q2 += lum; n2++; }
                        else { q3 += lum; n3++; }
                    }
                }
            }
            int m0 = n0 > 0 ? q0 / n0 : 0, m1 = n1 > 0 ? q1 / n1 : 0;
            int m2 = n2 > 0 ? q2 / n2 : 0, m3 = n3 > 0 ? q3 / n3 : 0;
            return (m0 << 12) | (m1 << 8) | (m2 << 4) | m3;
        } catch (Throwable t) {
            return Integer.MIN_VALUE;
        }
    }

    /** one leg of the live plan. extra carries the already-built U/V planes
     *  (index 0 = u, index 1 = v) so the chroma/greenness legs never
     *  re-extract (the plane-reuse law). Same geometry per leg as the
     *  v1.4.35 failure path. */
    private static String runLiveLeg(int leg, byte[] y, int w, int h,
            UvSource uv, byte[][] extra) {
        try {
            switch (leg) {
                case LEG_PLAIN:
                    return decodeClosed(y, w, h);
                case LEG_STRETCH: {
                    byte[] st = stretchLuma(y, w, h);
                    return st != null ? decodeClosed(st, w, h) : null;
                }
                case LEG_HALF: {
                    int hw = w / 2, hh = h / 2;
                    if (hw < 64 || hh < 64) return null;
                    byte[] hs = halfLuma(y, w, h);
                    return hs != null ? decodeClosed(hs, hw, hh) : null;
                }
                case LEG_CLOSE_FULL: {
                    byte[] cl = close3x3(y, w, h);
                    return cl != null ? decodeClosed(cl, w, h) : null;
                }
                case LEG_QUARTER: {
                    int hw = w / 2, hh = h / 2;
                    if (hw < 128 || hh < 128) return null;
                    byte[] hs = halfLuma(y, w, h);
                    int qw = hw / 2, qh = hh / 2;
                    if (hs == null || qw < 64 || qh < 64) return null;
                    byte[] qs = halfLuma(hs, hw, hh);
                    if (qs == null) return null;
                    byte[] cl = close3x3(qs, qw, qh);
                    return cl != null ? decodeClosed(cl, qw, qh) : null;
                }
                case LEG_CHROMA: {
                    if (extra == null || extra[0] == null || extra[1] == null)
                        return null;
                    int cw = uv != null ? uv.cw() : 0;
                    int ch = uv != null ? uv.ch() : 0;
                    byte[] chroma = (cw > 0 && ch > 0)
                            ? chromaOf(extra[0], extra[1], cw, ch) : null;
                    return chroma != null ? decodeChroma(chroma, cw, ch) : null;
                }
                case LEG_HALF_DILATE: {
                    int hw = w / 2, hh = h / 2;
                    if (hw < 64 || hh < 64) return null;
                    byte[] hs = halfLuma(y, w, h);
                    if (hs == null) return null;
                    byte[] dl = dilate3x3(hs, hw, hh);
                    return dl != null ? decodeClosed(dl, hw, hh) : null;
                }
                case LEG_GREEN: {
                    if (extra == null || extra[0] == null || extra[1] == null)
                        return null;
                    int cw = uv != null ? uv.cw() : 0;
                    int ch = uv != null ? uv.ch() : 0;
                    if (cw <= 0 || ch <= 0) return null;
                    byte[] green = greennessOfUv(extra[0], extra[1], y,
                            w, h, cw, ch);
                    return green != null ? decodeGreenness(green, cw, ch) : null;
                }
                case LEG_GREEN_HALF: {
                    // v1.4.37 (P2b) — THE HALF-RES ATTEMPT: the SAME green
                    // leg on the half-scale planes — the U/V planes pass
                    // halfChroma (the 2x2 mean keeps the soft dot chroma),
                    // the Y gate reads the halfLuma plane, the whole
                    // morphology kit runs on 1/4 the pixels. The floor
                    // skip reads the half plane's own max — the law scales
                    // to the plane it measures. The full-res green leg
                    // (LEG_GREEN) stays the second attempt.
                    if (extra == null || extra[0] == null || extra[1] == null)
                        return null;
                    int cw = uv != null ? uv.cw() : 0;
                    int ch = uv != null ? uv.ch() : 0;
                    if (cw <= 0 || ch <= 0) return null;
                    byte[] hu = halfChroma(extra[0], cw, ch);
                    byte[] hv = halfChroma(extra[1], cw, ch);
                    if (hu == null || hv == null) return null;
                    int hcw = (cw + 1) / 2, hch = (ch + 1) / 2;
                    if (hcw < 32 || hch < 32) return null;
                    byte[] hy = halfLuma(y, w, h);
                    byte[] green = greennessOfUv(hu, hv, hy,
                            w / 2, h / 2, hcw, hch);
                    return green != null ? decodeGreenness(green, hcw, hch) : null;
                }
                default:
                    return null;
            }
        } catch (Throwable t) {
            return null;
        }
    }

    // ------------------------------------------------- v1.4.37-beta2 (P1)
    // THE GALLERY ORCHESTRATOR (the 2 MB-chess.com-screenshot corpse): the
    // gallery path rode decodeRobust at EVERY scale — plain + the luma
    // ladder + the chroma leg + the closing legs + GREENNESS LAST (640-713),
    // then three full-frame rotations, then TEN crop windows each through
    // decodeMulti AGAIN (959-1019). A colored dot code paid every losing
    // leg at the screenshot's full pixel count before its winning geometry
    // ran — the field's "2 MB chess.com shot slow, WhatsApp shot fast" is
    // exactly the pixel-count law (cost rides PIXELS, not JPEG bytes).
    //
    // The live path solved the same corpse in v1.4.36/37 with the leg plan
    // (decodeLiveFrame). The gallery now rides the SAME shape — with the
    // leg order evidence-timed on the committed real photo at the
    // screenshot scale (scripts/v1437b/VERIFICATION.md, 2026-12-01):
    //   plain 91 ms miss / green-full 589 ms MISS (the full-frame plane
    //   loses the geometry at this scale) / center-80% crop 298 ms HIT —
    // so on the colored branch the cheap half-res green attempt rides
    // first, the CENTER crop second (the measured winner), and the
    // expensive full-res green leg stays available later in the plan
    // (nothing is removed — the ladder reorders, it never drops).

    public static final int GLEG_PLAIN = 0;        // plain + invert, dual binarizer
    public static final int GLEG_GREEN_HALF = 1;   // the half-scale greenness plane
    public static final int GLEG_CENTER = 2;       // the center 80% window through decodeMulti
    public static final int GLEG_LUMA = 3;         // stretch + half + close-full + quarter
    public static final int GLEG_CHROMA = 4;       // the chroma-spread plane (half-res)
    public static final int GLEG_HALF_DILATE = 5;  // half + dilate3x3
    public static final int GLEG_GREEN_FULL = 6;   // the full-res greenness plane
    public static final int GLEG_ROT = 7;          // the 90/180/270 luma rotations
    public static final int GLEG_CROPS = 8;        // the remaining 9 windows through decodeMulti
    public static final int GLEG_COUNT = 9;

    public static String glegName(int leg) {
        switch (leg) {
            case GLEG_PLAIN: return "plain";
            case GLEG_GREEN_HALF: return "green-half";
            case GLEG_CENTER: return "center";
            case GLEG_LUMA: return "luma";
            case GLEG_CHROMA: return "chroma";
            case GLEG_HALF_DILATE: return "half-dilate";
            case GLEG_GREEN_FULL: return "green";
            case GLEG_ROT: return "rot";
            case GLEG_CROPS: return "crops";
            default: return "?";
        }
    }

    /** the gallery's session leg memory — the last winning leg rides first
     *  on the NEXT scale rung (and the next pick of the same scanner
     *  session). Reset when the scanner opens (QrScanActivity.pickFromGallery),
     *  exactly like the live path's resetLiveLegMemory per openCamera. */
    public static volatile int lastGalleryWinningLeg = -1;

    public static void resetGalleryLegMemory() { lastGalleryWinningLeg = -1; }

    /** per-decode diag: the executed plan (in order) + the per-leg ms —
     *  read by QrScanActivity's "qr gallery plan=" line. */
    public static volatile int[] lastGalleryPlan = new int[0];
    public static volatile long[] lastGalleryLegMs = new long[0];

    /** v1.4.37-beta2 — PURE (probe-pinned): the 2x2-mean half-scale of an
     *  ARGB buffer (the half-res greenness attempt's input). Both output
     *  dims >= 1 guaranteed; null on degenerate input. */
    public static int[] halfArgb(int[] px, int w, int h) {
        if (px == null || w <= 0 || h <= 0 || px.length < w * h) return null;
        int hw = w / 2, hh = h / 2;
        if (hw < 1 || hh < 1) return null;
        int[] out = new int[hw * hh];
        for (int y = 0; y < hh; y++) {
            int r0 = (y * 2) * w, r1 = (y * 2 + 1) * w;
            int orow = y * hw;
            for (int x = 0; x < hw; x++) {
                int x0 = x * 2, x1 = x * 2 + 1;
                int a = px[r0 + x0], b = px[r0 + x1], c = px[r1 + x0], d = px[r1 + x1];
                int al = (((a >>> 24) & 255) + ((b >>> 24) & 255)
                        + ((c >>> 24) & 255) + ((d >>> 24) & 255)) >> 2;
                int rr = (((a >> 16) & 255) + ((b >> 16) & 255)
                        + ((c >> 16) & 255) + ((d >> 16) & 255)) >> 2;
                int gg = (((a >> 8) & 255) + ((b >> 8) & 255)
                        + ((c >> 8) & 255) + ((d >> 8) & 255)) >> 2;
                int bb = ((a & 255) + (b & 255) + (c & 255) + (d & 255)) >> 2;
                out[orow + x] = (al << 24) | (rr << 16) | (gg << 8) | bb;
            }
        }
        return out;
    }

    /** one gallery leg (the plane-reuse law: y0/luma is built once and
     *  handed to every leg that wants it). */
    private static String runGalleryLeg(int leg, int[] px, int w, int h,
            byte[] y0, boolean colored) {
        try {
            switch (leg) {
                case GLEG_PLAIN:
                    return decode(px, w, h);
                case GLEG_GREEN_HALF: {
                    int[] half = halfArgb(px, w, h);
                    if (half == null) return null;
                    int hw = w / 2, hh = h / 2;
                    byte[] g = greennessOfArgb(half, hw, hh);
                    return g != null ? decodeGreenness(g, hw, hh) : null;
                }
                case GLEG_CENTER: {
                    int m10 = w / 10, v10 = h / 10;
                    int[] crop = cropArgb(px, w, h, m10, v10, w - m10, h - v10);
                    return crop != null
                            ? decodeMulti(crop, w - 2 * m10, h - 2 * v10) : null;
                }
                case GLEG_LUMA: {
                    if (y0 == null) y0 = lumaOf(px, w, h);
                    if (y0 == null) return null;
                    String r = decodeClosed(stretchLuma(y0, w, h), w, h);
                    if (r != null) return r;
                    int hw = w / 2, hh = h / 2;
                    if (hw < 64 || hh < 64) return null;
                    byte[] hs = halfLuma(y0, w, h);
                    r = hs != null ? decodeClosed(hs, hw, hh) : null;
                    if (r != null) return r;
                    byte[] cl = hs != null ? close3x3(hs, hw, hh) : null;
                    r = cl != null ? decodeClosed(cl, hw, hh) : null;
                    if (r != null) return r;
                    int qw = hw / 2, qh = hh / 2;
                    if (hs == null || qw < 64 || qh < 64) return null;
                    byte[] qs = halfLuma(hs, hw, hh);
                    if (qs == null) return null;
                    byte[] cl2 = close3x3(qs, qw, qh);
                    return cl2 != null ? decodeClosed(cl2, qw, qh) : null;
                }
                case GLEG_CHROMA: {
                    byte[] chroma = chromaOfArgb(px, w, h);
                    return chroma != null
                            ? decodeChroma(chroma, (w + 1) / 2, (h + 1) / 2)
                            : null;
                }
                case GLEG_HALF_DILATE: {
                    if (y0 == null) y0 = lumaOf(px, w, h);
                    int hw = w / 2, hh = h / 2;
                    if (y0 == null || hw < 64 || hh < 64) return null;
                    byte[] hs = halfLuma(y0, w, h);
                    if (hs == null) return null;
                    byte[] dl = dilate3x3(hs, hw, hh);
                    return dl != null ? decodeClosed(dl, hw, hh) : null;
                }
                case GLEG_GREEN_FULL: {
                    byte[] g = greennessOfArgb(px, w, h);
                    return g != null ? decodeGreenness(g, w, h) : null;
                }
                case GLEG_ROT: {
                    if (y0 == null) y0 = lumaOf(px, w, h);
                    if (y0 == null) return null;
                    byte[] y90 = rotate90Luma(y0, w, h);
                    if (y90 == null) return null;
                    int w90 = h, h90 = w;
                    String r = decodeClosed(y90, w90, h90);
                    if (r != null) return r;
                    byte[] y180 = rotate90Luma(y90, w90, h90);
                    if (y180 == null) return null;
                    r = decodeClosed(y180, w, h);
                    if (r != null) return r;
                    byte[] y270 = rotate90Luma(y180, w, h);
                    return y270 != null ? decodeClosed(y270, w90, h90) : null;
                }
                case GLEG_CROPS: {
                    // the remaining 9 windows (the center 80% rode GLEG_CENTER)
                    int m10 = w / 10, v10 = h / 10;
                    int w3 = w / 3, h3 = h / 3;
                    int[][] wins = {
                            {0, 0, w / 2 + m10, h / 2 + v10},          // top-left
                            {w / 2 - m10, 0, w, h / 2 + v10},          // top-right
                            {0, h / 2 - v10, w / 2 + m10, h},          // bottom-left
                            {w / 2 - m10, h / 2 - v10, w, h},          // bottom-right
                            {0, 0, w3, h3},                            // the tight thirds
                            {2 * w3, 0, w, h3},
                            {0, 2 * h3, w3, h},
                            {2 * w3, 2 * h3, w, h},
                            {w3, h3, 2 * w3, 2 * h3}
                    };
                    for (int[] win : wins) {
                        int[] crop = cropArgb(px, w, h, win[0], win[1], win[2], win[3]);
                        if (crop == null) continue;
                        String r = decodeMulti(crop, win[2] - win[0], win[3] - win[1]);
                        if (r != null) return r;
                    }
                    return null;
                }
                default:
                    return null;
            }
        } catch (Throwable t) {
            return null;
        }
    }

    /** THE GALLERY FRAME DECODE (the v1.4.37-beta2 gallery entry): the
     *  decodeRobust leg kit, orchestrated with the live plan's shape —
     *  session memory first, plain, ONE chroma probe (the spread branch),
     *  the evidence-timed order above, every leg timed for the
     *  "qr gallery plan=" diag. Same geometry per leg as decodeRobust's
     *  kit — the committed fixtures decode identically. */
    public static String decodeGalleryFrame(int[] px, int w, int h) {
        if (px == null || w <= 0 || h <= 0 || px.length < w * h) return null;
        int[] plan = new int[GLEG_COUNT + 1];
        long[] ms = new long[GLEG_COUNT + 1];
        int n = 0;
        String hit = null;
        int winner = -1;
        try {
            // ONE chroma probe (the spread branch) — chromaOfArgb is the
            // half-res plane by construction, so the probe is cheap; its
            // plane is REUSED by the chroma leg (the plane-reuse law).
            byte[] chroma = null;
            boolean colored = false;
            try {
                chroma = chromaOfArgb(px, w, h);
                colored = chroma != null && chromaMaxSpread(chroma) >= 8;
            } catch (Throwable ignored) {}
            byte[] y0 = null;
            // 1. the session memory rides first (the winner of the previous
            //    scale rung / pick — the live plan's law)
            int memory = lastGalleryWinningLeg;
            if (memory > GLEG_PLAIN && memory < GLEG_COUNT) {
                long t0 = System.nanoTime();
                hit = runGalleryLeg(memory, px, w, h, y0, colored);
                long t1 = System.nanoTime();
                plan[n] = memory;
                ms[n] = (t1 - t0) / 1000000;
                n++;
                if (hit != null) winner = memory;
            }
            // 2. plain (most clean screenshots exit here)
            if (hit == null) {
                long t0 = System.nanoTime();
                hit = runGalleryLeg(GLEG_PLAIN, px, w, h, y0, colored);
                long t1 = System.nanoTime();
                plan[n] = GLEG_PLAIN;
                ms[n] = (t1 - t0) / 1000000;
                n++;
                if (hit != null) winner = GLEG_PLAIN;
            }
            // 3. the evidence-timed order per branch
            int[] rest = colored
                    ? new int[]{GLEG_GREEN_HALF, GLEG_CENTER, GLEG_LUMA,
                                GLEG_CHROMA, GLEG_HALF_DILATE, GLEG_GREEN_FULL,
                                GLEG_ROT, GLEG_CROPS}
                    : new int[]{GLEG_LUMA, GLEG_CHROMA, GLEG_HALF_DILATE,
                                GLEG_CENTER, GLEG_GREEN_HALF, GLEG_GREEN_FULL,
                                GLEG_ROT, GLEG_CROPS};
            for (int leg : rest) {
                if (hit != null) break;
                long ta = System.nanoTime();
                hit = runGalleryLeg(leg, px, w, h, y0, colored);
                long tb = System.nanoTime();
                plan[n] = leg;
                ms[n] = (tb - ta) / 1000000;
                n++;
                if (hit != null) winner = leg;
            }
        } catch (Throwable t) {
            hit = null;
        }
        lastGalleryPlan = java.util.Arrays.copyOf(plan, n);
        lastGalleryLegMs = java.util.Arrays.copyOf(ms, n);
        if (hit != null && !hit.trim().isEmpty() && winner >= 0) {
            lastGalleryWinningLeg = winner;
            return hit;
        }
        return (hit != null && !hit.trim().isEmpty()) ? hit : null;
    }

    /**
     * Encode text into a QR code as ARGB pixels (black modules on white).
     * Returns null when the text cannot be encoded (empty / too long).
     */
    public static int[] encode(String text, int sizePx) {
        try {
            if (text == null || text.isEmpty() || sizePx < 64) return null;
            Map<EncodeHintType, Object> hints = new EnumMap<>(EncodeHintType.class);
            hints.put(EncodeHintType.ERROR_CORRECTION, ErrorCorrectionLevel.M);
            hints.put(EncodeHintType.MARGIN, 4);          // 4-module quiet zone
            hints.put(EncodeHintType.CHARACTER_SET, "UTF-8");
            com.google.zxing.common.BitMatrix m = new QRCodeWriter()
                    .encode(text, BarcodeFormat.QR_CODE, sizePx, sizePx, hints);
            int[] out = new int[sizePx * sizePx];
            for (int y = 0; y < sizePx; y++) {
                for (int x = 0; x < sizePx; x++) {
                    out[y * sizePx + x] = m.get(x, y) ? 0xFF000000 : 0xFFFFFFFF;
                }
            }
            return out;
        } catch (Throwable t) {
            return null;
        }
    }
}
