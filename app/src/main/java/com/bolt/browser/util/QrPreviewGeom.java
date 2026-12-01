package com.bolt.browser.util;

/**
 * v1.4.35 — THE PREVIEW GEOMETRY, AS ONE PURE FUNCTION (no Android imports;
 * compiles standalone for the gates). The whole preview transform recipe —
 * the angle, the undo, the letterbox scale — lives here so the gates run
 * the REAL numbers the app shows, not a transcription.
 *
 * THE ALWAYS-FILL LAW (the v1.4.35 field corpse): TextureView's implicit
 * buffer->view mapping is the ANISOTROPIC FILL stretch — the buffer is
 * stretched to the view bounds, whatever the shapes. The undo is therefore
 * (bufW/viewW, bufH/viewH) ALWAYS: per-axis, exactly inverting the implicit
 * stretch. The v1.4.31-34 undo chain (measured -> table -> fill) was
 * guesswork on top of that contract: the device table said uniform COVER
 * for the field device (RMX2020), the calibration raced a timeout, and the
 * persisted user offset rode the WRONG-GUESS table — the field diag read
 * mode=table theta=0 content=720x540 on a FILL device and the preview
 * painted a 252x540 strip (anisotropy 2.859). v1.4.35 deletes the guesswork
 * as the APPLIED path: the always-fill undo composes with the FILL implicit
 * to exactly 1.000 on EVERY device (measured: diag-only, see QrScanActivity).
 *
 * THE ANGLE LAW: theta = (sensor - display - producerRot + 360) % 360 —
 * the classic JPEG-orientation angle minus the producer's own baked
 * rotation (a rotation in the SurfaceTexture producer transform is part of
 * the DISPLAYED content — TextureView applies it internally — so theta
 * subtracts it, never adds it again). NO base-angle table, NO persisted
 * offset: the v1.4.32-34 additive stack (base + persisted offset + the
 * producer flip) was unstable under the producer probe — the same held
 * device read theta 0 with producer=0 and 270 with producer=270 (the
 * 90-deg shift corpse). The v1.4.35 angle is a pure function of the three
 * live inputs; the rotate button's session-only offset (never persisted)
 * adds last, user-sees-render-wins.
 */
public final class QrPreviewGeom {

    private QrPreviewGeom() {}

    /** THE ANGLE LAW (PURE): the upright angle for (sensor, display,
     *  producerRot) — no table, no offset, wraps at 360. */
    public static int thetaFor(int sensor, int display, int producerRot) {
        return (((sensor - display - producerRot) % 360) + 360) % 360;
    }

    /** THE ANGLE LAW with the session-only user correction (PURE): the
     *  button's +90 taps add last (0/90/180/270); never persisted. */
    public static int thetaFor(int sensor, int display, int producerRot,
            int userOffset) {
        return (((sensor - display - producerRot + userOffset) % 360) + 360) % 360;
    }

    /** THE ALWAYS-FILL UNDO (PURE): the per-axis undo of TextureView's
     *  implicit FILL stretch — {bufW/viewW, bufH/viewH} ALWAYS. Returns
     *  null on degenerate dims (the caller skips the undo and the recipe
     *  still centers). */
    public static float[] undoFill(int bufW, int bufH, int viewW, int viewH) {
        if (viewW <= 0 || viewH <= 0 || bufW <= 0 || bufH <= 0) return null;
        return new float[]{bufW / (float) viewW, bufH / (float) viewH};
    }

    /** THE LETTERBOX SCALE (PURE, v1.4.34 law unchanged): fit the upright
     *  content inside the view, uniform, centered — min() of the two fits.
     *  The whole scene stays visible, aspect-true, uniform bars on the
     *  overflow axis. */
    public static float letterboxScale(float contentW, float contentH,
            int viewW, int viewH) {
        if (contentW <= 0 || contentH <= 0 || viewW <= 0 || viewH <= 0) return 1f;
        return Math.min(viewW / contentW, viewH / contentH);
    }

    /** the upright content dims for a theta (PURE): the ACTIVE (scene)
     *  dims swap when theta is a quarter-turn. */
    public static float[] uprightDims(int activeW, int activeH, int theta) {
        boolean swap = ((theta % 180) + 180) % 180 != 0;
        return swap
                ? new float[]{activeH, activeW}
                : new float[]{activeW, activeH};
    }

    /** THE DISPLAY-CHAIN COMPOSITION (PURE, the V2 gate's subject): the
     *  compound anisotropy of the FULL displayed chain — the implicit FILL
     *  stretch (buffer -> view) COMPOSED with the always-fill undo. On the
     *  always-fill law this is 1.000 by construction on every device; a
     *  wrong-mode undo (the corpse classes) reads far off 1.000. Composed
     *  in VIEW SPACE: implicit maps buffer->view (view = buf * fill),
     *  undo maps view->buffer before the recipe. The recipe's uniform
     *  scale/rotation part is isometric and carries no anisotropy. */
    public static float chainAnisotropy(int bufW, int bufH, int viewW,
            int viewH) {
        float[] undo = undoFill(bufW, bufH, viewW, viewH);
        if (undo == null) return 1f;
        // implicit per-axis: buffer pixel -> view pixels
        float impX = viewW / (float) bufW;
        float impY = viewH / (float) bufH;
        float ax = undo[0] * impX;   // == 1.0 by construction
        float ay = undo[1] * impY;
        if (!(ax > 0f) || !(ay > 0f) || Float.isNaN(ax) || Float.isNaN(ay)) return 1f;
        return Math.max(ax, ay) / Math.min(ax, ay);
    }
}
