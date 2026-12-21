package com.bolt.browser.util;

import android.graphics.Bitmap;
import android.graphics.BitmapFactory;
import android.net.Uri;

import java.io.InputStream;

/**
 * v1.3.32 — Android glue over {@link QrCore}: Bitmap ↔ int[] pixels.
 *
 * The Google-transfer flow never needs a live camera — the Google
 * Authenticator export QR is shown on THIS phone, so the natural capture is
 * a screenshot (or a photo of a second device's screen), picked through the
 * system image picker (ACTION_GET_CONTENT needs no runtime permission).
 * Big screenshots are downsampled before decode: ZXing works on 1–2 MP
 * images quickly, but a 4 MP+ buffer is needlessly slow on a 3 GB device.
 */
public final class Qr {

    private Qr() {}

    /** v1.4.28 — the full-resolution ceiling for the gallery ladder's FIRST
     *  pass: photos up to this size ride their OWN pixels before any
     *  downsample (a 12 MP photo = 48 MB int[] + bitmap — accepted for a
     *  one-shot gallery decode; a 24 MP photo = 96 MB still clears on the
     *  3 GB floor). Above the ceiling the full pass starts at the memory
     *  law's sample instead — a 50 MP panorama never OOMs the pick. */
    private static final long FULL_RES_MAX = 24_000_000L;

    /** Decode a QR from a Bitmap (returns null when none found). */
    public static String decode(Bitmap bmp) {
        if (bmp == null) return null;
        Bitmap b = bmp;
        // downsample very large images (photos of another screen)
        int maxDim = Math.max(b.getWidth(), b.getHeight());
        if (maxDim > 2000) {
            float scale = 1600f / maxDim;
            b = Bitmap.createScaledBitmap(b, Math.round(b.getWidth() * scale),
                    Math.round(b.getHeight() * scale), true);
        }
        int w = b.getWidth(), h = b.getHeight();
        int[] px = new int[w * h];
        b.getPixels(px, 0, w, 0, 0, w, h);
        return QrCore.decode(px, w, h);
    }

    /** v1.4.37-beta2 — the gallery diag state: the executed rung scale
     *  (the winning rung's long edge, 0 when nothing hit) + whether the
     *  session leg memory rode. Read by QrScanActivity's
     *  "qr gallery plan=/winner=/ms=/scale=" line. */
    public static volatile int lastGalleryScale = 0;
    public static volatile boolean lastGalleryMemRode = false;
    public static volatile long lastGalleryMs = 0;

    /**
     * Open the picked image (content:// or file://) and decode any QR
     * inside it. Returns the QR text or null (absent / unreadable / IO
     * error).
     *
     * v1.4.27 — THE ROBUST GALLERY LADDER (the "photo-from-device not
     * detected" corpse): the old flow decoded ONCE at ~2000 px and ran the
     * plain two-attempt decode on it — a QR that occupies part of a large
     * or stylized/low-contrast photo never survived. Every scale rides the
     * multi-pass kit the camera uses.
     * v1.4.28 — FULL RESOLUTION FIRST (the "stylized QR in a 12 MP photo
     * not detected" corpse): the ladder opened with the TRUE full-res
     * pass, then the ≤8 MP sample, then the downscales — every scale
     * through the full robust kit.
     * v1.4.37-beta2 (P1) — THE ~2 MP FIRST PASS + THE GALLERY
     * ORCHESTRATOR (dated 2026-12-01; re-points the v1.4.28
     * full-res-first order — test_v1428.py's pins move with it, its
     * small-stylized-code corpse fixture still decodes through the
     * full-res rung below): the field's "2 MB chess.com screenshot slow,
     * WhatsApp screenshot fast" proved the cost rides PIXELS, not JPEG
     * bytes, and decodeRobust's walk pays every losing leg at the
     * screenshot's full count before the winning geometry. The ladder
     * now:
     *  (0) pre-rotates by EXIF orientation (a rotated JPEG used to spend
     *      every leg on sideways pixels);
     *  (1) opens at the SMALLEST inSampleSize holding ~2.6 MP — a
     *      screenshot rides its own pixels (sample 1), a 12 MP photo
     *      starts at sample 8 — through QrCore.decodeGalleryFrame (the
     *      live plan's shape: memory first, plain, the half-res chroma
     *      probe + the spread branch, the evidence-timed order);
     *  (2) falls down the downscale rungs (maxDim, 1200, 800) — a small
     *      code sometimes binarizes only at downsampled geometry;
     *  (3) keeps the TRUE full-resolution pass as a LATER rung (the
     *      v1.4.28 corpse class; bounded at FULL_RES_MAX);
     *  (4) keeps the ≤8 MP memory-law rung between them (dedup by
     *      decoded dims — a rung that materializes the same bitmap as
     *      another rung rides once);
     *  (5) and if EVERYTHING missed, one decodeRobust pass at the ~2 MP
     *      rung — the corpse-fixture safety net (the rotations + the ten
     *      windows in their classic order), so no fixture the old ladder
     *      cracked can regress.
     */
    public static String decodeUri(android.content.Context ctx, Uri uri, int maxDim) {
        long t0 = android.os.SystemClock.elapsedRealtime();
        QrCore.resetGalleryLegMemory();
        lastGalleryScale = 0;
        lastGalleryMemRode = false;
        try {
            // bounds
            InputStream in = ctx.getContentResolver().openInputStream(uri);
            if (in == null) return null;
            BitmapFactory.Options o = new BitmapFactory.Options();
            o.inJustDecodeBounds = true;
            BitmapFactory.decodeStream(in, null, o);
            try { in.close(); } catch (Throwable ignored) {}
            int w = o.outWidth, h = o.outHeight;
            if (w <= 0 || h <= 0) return null;
            // (0) the EXIF orientation (the pre-rotation rides every rung)
            int exifRot = readExifRotation(ctx, uri);

            // the rung samples: (1) ~2.6 MP cap; the ≤8 MP memory law; and
            // the true full res (sample 1) as the LATER rung
            int sFirst = 1;
            while ((long) (w / sFirst) * (h / sFirst) > 2_600_000L) sFirst *= 2;
            int s8 = 1;
            while ((long) (w / s8) * (h / s8) > 8_000_000L) s8 *= 2;
            long mp = (long) w * h;
            boolean fullRung = mp <= FULL_RES_MAX;

            // rung 1: the ~2.6 MP first pass
            long memBefore = QrCore.lastGalleryWinningLeg;
            lastGalleryMemRode = memBefore > QrCore.GLEG_PLAIN;
            String r = decodeRung(ctx, uri, sFirst, exifRot, maxDim);
            if (r != null) return r;
            // rungs 2-4: the downscale rungs (maxDim -> 1200 -> 800), each
            // decoded from the source at the matching sample (dedup by dims)
            int longEdge = Math.max(w / sFirst, h / sFirst);
            int[] targets = {Math.max(600, maxDim), 1200, 800};
            int lastSample = sFirst;
            int lastLong = longEdge;
            for (int target : targets) {
                if (lastLong <= target + 80) continue;   // effectively same scale
                int s = lastSample;
                while (Math.max(w / s, h / s) > target) s *= 2;
                if (s == lastSample) continue;
                r = decodeRung(ctx, uri, s, exifRot, maxDim);
                if (r != null) return r;
                lastSample = s;
                lastLong = Math.max(w / s, h / s);
            }
            // rung 5: the ≤8 MP memory-law rung (dedup)
            if (s8 > lastSample) {
                r = decodeRung(ctx, uri, s8, exifRot, maxDim);
                if (r != null) return r;
                lastSample = s8;
            }
            // rung 6: the TRUE full res (the v1.4.28 corpse class; later, not
            // first — the dated re-point)
            if (fullRung && 1 > lastSample) {
                r = decodeRung(ctx, uri, 1, exifRot, maxDim);
                if (r != null) return r;
            }
            // (5) THE SAFETY NET: one classic decodeRobust pass at the first
            // rung's scale — the corpse fixtures (test_v1428's small
            // stylized code) crack through the rotations + ten windows in
            // their classic order.
            r = decodeRobustAtSample(ctx, uri, sFirst, exifRot);
            return r;
        } catch (Throwable t) {
            return null;
        } finally {
            lastGalleryMs = android.os.SystemClock.elapsedRealtime() - t0;
        }
    }

    /** v1.4.37-beta2 — the EXIF pre-rotation (PURE per stream): 0/90/180/
     *  270; 0 = nothing to do (normal or unknown orientation). */
    private static int readExifRotation(android.content.Context ctx, Uri uri) {
        try {
            InputStream in = ctx.getContentResolver().openInputStream(uri);
            if (in == null) return 0;
            android.media.ExifInterface ex;
            try {
                ex = new android.media.ExifInterface(in);
            } finally {
                try { in.close(); } catch (Throwable ignored) {}
            }
            int ori = ex.getAttributeInt(android.media.ExifInterface.TAG_ORIENTATION,
                    android.media.ExifInterface.ORIENTATION_NORMAL);
            switch (ori) {
                case android.media.ExifInterface.ORIENTATION_ROTATE_90: return 90;
                case android.media.ExifInterface.ORIENTATION_ROTATE_180: return 180;
                case android.media.ExifInterface.ORIENTATION_ROTATE_270: return 270;
                default: return 0;
            }
        } catch (Throwable t) {
            return 0;
        }
    }

    /** v1.4.37-beta2 — decode one ladder rung straight from the source at
     *  [sample], pre-rotate by [exifRot], run the gallery orchestrator;
     *  records the diag state on a hit. */
    private static String decodeRung(android.content.Context ctx, Uri uri,
            int sample, int exifRot, int maxDim) {
        Bitmap b = null;
        try {
            InputStream in = ctx.getContentResolver().openInputStream(uri);
            if (in == null) return null;
            BitmapFactory.Options o = new BitmapFactory.Options();
            o.inSampleSize = sample;
            b = BitmapFactory.decodeStream(in, null, o);
            try { in.close(); } catch (Throwable ignored) {}
            if (b == null) return null;
            b = preRotate(b, exifRot);
            int bw = b.getWidth(), bh = b.getHeight();
            // the downscale rung's exact target (the createScaledBitmap leg
            // of the old ladder — inSampleSize alone cannot hit 1200/800)
            int longEdge = Math.max(bw, bh);
            if (maxDim > 0 && longEdge > maxDim) {
                float f = (float) maxDim / longEdge;
                Bitmap s = Bitmap.createScaledBitmap(b,
                        Math.max(1, Math.round(bw * f)),
                        Math.max(1, Math.round(bh * f)), true);
                if (s != null && s != b) {
                    b.recycle();
                    b = s;
                    bw = b.getWidth();
                    bh = b.getHeight();
                }
            }
            int[] px = new int[bw * bh];
            b.getPixels(px, 0, bw, 0, 0, bw, bh);
            String r = QrCore.decodeGalleryFrame(px, bw, bh);
            if (r != null) lastGalleryScale = Math.max(bw, bh);
            return r;
        } catch (Throwable t) {
            return null;   // OOM etc: the ladder continues
        } finally {
            if (b != null) try { b.recycle(); } catch (Throwable ignored) {}
        }
    }

    /** v1.4.37-beta2 — the corpse safety net: the classic decodeRobust
     *  kit at one sample (the rotations + ten windows in their classic
     *  order), pre-rotated by EXIF. */
    private static String decodeRobustAtSample(android.content.Context ctx,
            Uri uri, int sample, int exifRot) {
        Bitmap b = null;
        try {
            InputStream in = ctx.getContentResolver().openInputStream(uri);
            if (in == null) return null;
            BitmapFactory.Options o = new BitmapFactory.Options();
            o.inSampleSize = sample;
            b = BitmapFactory.decodeStream(in, null, o);
            try { in.close(); } catch (Throwable ignored) {}
            if (b == null) return null;
            b = preRotate(b, exifRot);
            int bw = b.getWidth(), bh = b.getHeight();
            int[] px = new int[bw * bh];
            b.getPixels(px, 0, bw, 0, 0, bw, bh);
            return QrCore.decodeRobust(px, bw, bh);
        } catch (Throwable t) {
            return null;
        } finally {
            if (b != null) try { b.recycle(); } catch (Throwable ignored) {}
        }
    }

    /** v1.4.37-beta2 — EXIF pre-rotation on a decoded bitmap (the caller
     *  owns the original; a rotation returns a NEW bitmap and recycles
     *  the source). */
    private static Bitmap preRotate(Bitmap b, int deg) {
        if (b == null || deg == 0) return b;
        try {
            android.graphics.Matrix m = new android.graphics.Matrix();
            m.postRotate(deg);
            Bitmap r = Bitmap.createBitmap(b, 0, 0, b.getWidth(),
                    b.getHeight(), m, true);
            if (r != null && r != b) b.recycle();
            return r;
        } catch (Throwable t) {
            return b;
        }
    }

    /** Render text as a QR Bitmap (black on white — scanners require the
     *  light background regardless of the app theme). Null when undecodable. */
    public static Bitmap encodeBitmap(String text, int sizePx) {
        int[] px = QrCore.encode(text, sizePx);
        if (px == null) return null;
        return Bitmap.createBitmap(px, sizePx, sizePx, Bitmap.Config.ARGB_8888);
    }
}
