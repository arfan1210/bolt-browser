package com.bolt.browser.util;

/**
 * v1.4.35 — THE PREVIEW GEOMETRY, AS ONE PURE FUNCTION (no Android imports;
 * compiles standalone for the gates). The whole preview transform recipe —
 * the angle, the undo, the letterbox scale — lives here so the gates run
 * the REAL numbers the app shows, not a transcription.
 *
 * v1.4.37 — RETIRED FROM THE LIVE PATH (dated 2026-12-01, P1): the scanner
 * rides CameraX now — Preview owns the display transform (every HAL /
 * producer quirk, re-derived on configuration change) and ImageAnalysis
 * supplies truthful rotationDegrees per frame, so no call site consumes
 * thetaFor/netDisplayed/undoFill/letterboxScale anymore. The class SURVIVES
 * deliberately: fifteen committed gate rungs compile this pure math and the
 * geometry record (the producer-flip corpse class of v1.4.30-36) is the
 * reason the CameraX migration exists — deleting the class would orphan the
 * gates for no functional gain. Nothing here runs in the app's live path
 * after this date.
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

    /** v1.4.36 — THE NET ROTATION LAW (PURE, the (a) fix): the DISPLAYED
     *  rotation of the buffer content — the producer's own baked turn PLUS
     *  the recipe's theta. uprightDims/letterbox must ride THIS, never
     *  theta alone: theta drops the producer's turn, so the upright dims
     *  mis-swap whenever the HAL bakes a rotation (the field corpse:
     *  producer=270 reads theta=180, dims never swap, the recipe frames a
     *  720x540 landscape box on the portrait view and the upright sensor
     *  frame — the stable full-width 720x960 — paints as the ~540x720
     *  strip in the field screenshot). With the honest formula theta =
     *  (sensor - display - producer), net = producer + theta = sensor -
     *  display: INDEPENDENT of the producer, exactly the upright angle —
     *  content=720x960 for EVERY producer quarter-turn and every held
     *  posture that rounds to the same gravity cell. */
    public static int netDisplayed(int producerRot, int theta) {
        return (((producerRot + theta) % 360) + 360) % 360;
    }

    /** v1.4.36 — THE POSTURE LAW (PURE, the (b) fix): the display-rotation
     *  equivalent of the gravity-rounded OrientationEventListener angle.
     *  The scanner activity is portrait-locked, so getRotation() is pinned
     *  at 0 and the classic formula loses the phone's physical turn — the
     *  stock camera's video follows the hold, Bolt's did not. The listener
     *  reports the device's rotation from its natural orientation (0 held
     *  vertical, quarter-turns after); the display-rotation convention is
     *  its complement (the same relation the camera1 preview-orientation
     *  snippets carry: (sensor - displayRotation) == (sensor + listener)
     *  mod 360). thetaFor subtracts the returned value: held vertical ->
     *  theta = sensor (upright scene); turned sideways -> theta moves a
     *  quarter-turn WITH the phone (the video follows the hold, like the
     *  stock app; the UI stays portrait-locked). */
    public static int displayDegForPosture(int postureDeg) {
        return (((360 - (postureDeg % 360)) % 360) + 360) % 360;
    }

    /** v1.4.36 — THE MEASURED ROTATION CORRECTION (PURE, the (c) fix):
     *  the per-device quarter-turn delta from the stripe solve's MARKER
     *  leg. arrival = the quarter-turn the pattern's marker DISPLAYED
     *  (the calibration capture is the identity view, so the marker names
     *  the producer transform's TRUE effect); predicted = the rotation
     *  the model trusted (the producer READ). correction = (predicted -
     *  arrival) mod 360 — 0 on an honest device; 90/180/270 when the read
     *  lied (the field device's producer transform reads 270 while the
     *  pixels carry no extra turn: theta over-rotated 180, the scene read
     *  +90 deg CW). The activity persists the correction ONCE per (model,
     *  sensor) and adds it to the applied rotation; with no measurement
     *  the always-fill undo + the JPEG-orientation formula stand alone
     *  (correction 0 — the fallback law). */
    public static int rotCorrection(int arrival, int predicted) {
        return ((((predicted - arrival) % 360) + 360) % 360);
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
