package com.bolt.browser.ui;

import android.Manifest;
import android.content.Context;
import android.content.Intent;
import android.content.pm.PackageManager;
import android.graphics.ImageFormat;
import android.graphics.Matrix;
import android.graphics.SurfaceTexture;
import android.hardware.camera2.CameraCaptureSession;
import android.hardware.camera2.CameraCharacteristics;
import android.hardware.camera2.CameraDevice;
import android.hardware.camera2.CameraManager;
import android.hardware.camera2.CaptureRequest;
import android.hardware.camera2.params.StreamConfigurationMap;
import android.media.Image;
import android.media.ImageReader;
import android.os.Bundle;
import android.os.Handler;
import android.os.HandlerThread;
import android.os.SystemClock;
import android.util.Size;
import android.view.Gravity;
import android.view.HapticFeedbackConstants;
import android.view.OrientationEventListener;
import android.view.Surface;
import android.view.TextureView;
import android.view.View;
import android.view.ViewGroup;
import android.view.WindowInsets;
import android.widget.FrameLayout;
import android.widget.ImageButton;
import android.widget.LinearLayout;
import android.widget.TextView;

import androidx.appcompat.app.AppCompatActivity;
import androidx.core.app.ActivityCompat;
import androidx.core.content.ContextCompat;

import com.bolt.browser.R;
import com.bolt.browser.util.Diag;
import com.bolt.browser.util.Fx;
import com.bolt.browser.util.Prefs;
import com.bolt.browser.util.Qr;
import com.bolt.browser.util.QrCore;
import com.bolt.browser.util.Ui;

import java.nio.ByteBuffer;
import java.util.Arrays;
import java.util.List;

/**
 * v1.3.37 — the live QR scanner (menu → "Scan QR code", plus the long-press
 * quick action). Pure camera2 + the ZXing core that already ships for the
 * authenticator — NO new dependency, NO CameraX, the APK stays ~4.7 MB.
 *
 * The scan pipeline: ImageReader YUV_420_888 frames arrive on a background
 * camera thread; only the Y (luminance) plane is extracted — de-strided into
 * a tight w*h buffer — and handed to {@link QrCore#decodeLuma}. Throttled to
 * one decode per 250 ms: acquireLatestImage() drops everything in between,
 * so a 30 fps preview decodes at 4 fps and the CPU stays idle the rest of
 * the time (3 GB devices).
 *
 * Rotation: the YUV stream is raw sensor orientation (usually rotated 90°
 * for a portrait-held phone) — the ZXing detector infers orientation from
 * the finder patterns, so it decodes as-is; no pixel rotation needed. The
 * PREVIEW stream is NOT rotated by camera2 (that was camera1's
 * setDisplayOrientation; the v1.3.37 comment believed otherwise and portrait
 * shipped with no transform = the squished preview) —
 * applyPreviewTransform rotates by (sensorOrientation - displayRotation)
 * and cover-scales, upright and aspect-true in every orientation
 * (the v1.3.88 fix).
 *
 * Permission / hardware failures degrade to the gallery path (decode a
 * photo/screenshot via {@link Qr#decodeUri} — the v1.3.32 engine), never a
 * dead end. The decoded TEXT comes back through setResult ("qr_text");
 * the caller decides what to do with URLs vs plain text, so the scanner is
 * reusable (future: live-scanning authenticator setup QRs).
 */
public class QrScanActivity extends AppCompatActivity {

    public static final String EXTRA_TEXT = "qr_text";
    private static final int REQ_PERM = 201;
    private static final int REQ_GALLERY = 300;

    private TextureView tvPreview;
    // v1.4.26 — THE BUFFER PIN (the half-screen / 90-degree mismatch corpse
    // on the portrait Realme): the dims the SurfaceTexture buffer is ACTUALLY
    // pinned to. The commit-visible surface arrives BEFORE the camera opens,
    // so the first pin is the 640x480 placeholder; openCamera/createSession
    // re-pin to the camera preview size and RE-APPLY the transform against
    // the ACTUAL buffer dims — the old code computed the matrix against
    // previewSize but only re-ran it on view-size changes (a buffer-size
    // change never fired onSurfaceTextureSizeChanged), so the rotate/
    // cover-scale never landed after the re-pin and the landscape sensor
    // buffer rode the view untransformed (half-screen + the 90-degree
    // mismatch). probe-pinned in scripts/test_v1426.py.
    private int bufW = 640, bufH = 480;
    // v1.4.27 — THE FIRST-FRAME RE-DERIVE + the re-pin budget: the first
    // delivered frame re-applies the transform (a surface that configured
    // before the view laid out carried a stale/identity matrix — the
    // bottom-half-black report), and the fills-both-axes assertion gets
    // ONE re-pin attempt (a surface resized after the pin re-pins its own
    // buffer). Both flags are one-shot so no layout storm loops.
    private boolean firstFrameSeen = false;
    private boolean pinRetried = false;
    // v1.4.30 — THE PRODUCER-TRANSFORM PROBE (the still-90°-off corpse on
    // the Realme after the v1.4.29 view-space fix: the cover/center
    // geometry was RIGHT but the ANGLE input could be wrong). Some HALs
    // encode a display rotation into the SurfaceTexture PRODUCER transform
    // (getTransformMatrix) — and TextureView ALREADY applies that matrix
    // internally when it draws, so a rotation found there is part of the
    // DISPLAYED content. Our theta must SUBTRACT it, not add it again.
    // probeProducer arms on the first frame and after every re-pin (the
    // producer can appear/change late — the buffer pin may be what wakes
    // it); the probe reads the matrix on the next delivered frame and
    // re-applies the transform when the rotation moved.
    private final float[] stMatrix = new float[16];
    private int producerRot = 0;
    private boolean probeProducer = true;
    // v1.4.35 — THE SESSION-ONLY USER OFFSET: the rotate button's +90 taps
    // live IN MEMORY ONLY (reset on every open) — the PERSISTED offset is
    // deleted with the base-angle table. The corpse: the v1.4.32-34 angle
    // was (sensor - display - producer + base + persistedOffset) — a stack
    // of guesses where the persisted pieces outlived the guesses they
    // corrected. The field held offset=270 under a WRONG base=270 table
    // entry (undoModeFor said uniform COVER while the device's implicit is
    // the anisotropic FILL stretch): the same held device read theta 0
    // with the producer at 0 and 270 with the producer at 270 — the
    // 90-deg shift — and the preview painted a 252x540 strip of a scene
    // whose decode plane carries 720x960. The v1.4.35 angle is a pure
    // function of the three LIVE inputs (sensor, display, producerRot);
    // the button's taps correct a live render and die with the session.
    // THE DATED MIGRATION (2026-11-30): onCreate deletes every persisted
    // qrUserOffset.* and qrRotOffset.* key once per open (see Prefs).
    private int userOffset = 0;
    // v1.4.36 — THE POSTURE INPUT (the (b) fix): the gravity-rounded
    // OrientationEventListener angle — the phone's PHYSICAL rotation from
    // its natural orientation, quarter-turned (0 held vertical, 90/180/270
    // after). The scanner is portrait-locked, so getRotation() reads 0
    // forever and the classic formula lost the hold — the stock camera's
    // video follows the phone, Bolt's did not. thetaFor now subtracts
    // displayDegForPosture(postureDeg): held vertical -> upright scene;
    // turned sideways -> the video turns WITH the phone (the UI stays
    // portrait-locked). ORIENTATION_UNKNOWN keeps the last value.
    private int postureDeg = 0;
    private OrientationEventListener postureListener;
    // v1.4.35 — THE UNDO IS THE ALWAYS-FILL LAW: undo = (bufW/viewW,
    // bufH/viewH) ALWAYS (see QrPreviewGeom). The v1.4.31-34 undo CHAIN
    // (measured -> table -> fill) is deleted from the APPLIED path — it
    // was guesswork on top of TextureView's actual contract (the buffer is
    // FILL-stretched to the view bounds), and the field device rode the
    // chain's WRONG leg (the table's cover-undo) to the 252x540 strip.
    // The stripe calibration below survives as DIAGNOSTIC EVIDENCE ONLY:
    // it measures the device's implicit affine and logs it (qr calib ok/
    // fail) but NEVER drives the matrix — its only remaining reader is
    // the diag's agree= field, which records how close the always-fill
    // undo sits to what the device actually did (the read-back evidence).
    private static final String UNDO_MODE_APPLIED = "fill";   // always
    private String undoMode = UNDO_MODE_APPLIED;              // the diag's mode= field
    private boolean calibArmed = false, calibDone = false;
    private float calibIx = -1f, calibIy = -1f, calibTx = Float.NaN, calibTy = Float.NaN;
    // v1.4.34 — THE CONVERGENCE RETRY (the one-shot corpse: a single
    // blurred/missed pattern frame killed the measured leg for the WHOLE
    // session — the field's calib-fail line with no second chance).
    // calibAttempts counts the ARMS of this session; the first failed solve
    // re-arms ONCE with 2.7x wider stripes (stripeWidthFor). The bounded
    // 900ms timeout still caps the whole round.
    private int calibAttempts = 0;
    // v1.4.34 — THE DUAL-PRIOR VERDICT (the diag): which implicit model the
    // accepted solve agreed with ("fill" | "cover"), or "reject"; the fail
    // line names the NEARER prior (the table-growth evidence).
    private String calibVerdict = null;
    private ImageButton btnTorch;
    private View scanLine;
    private TextView tvHint;
    private TextView rotBadge;
    private LinearLayout topBar, bottomBar;

    private CameraDevice camera;
    private CameraCaptureSession session;
    private Surface previewSurface;
    private Size previewSize, yuvSize;
    private ImageReader reader;
    private HandlerThread camThread;
    private Handler camHandler;
    private android.animation.ValueAnimator scanAnim;
    private int sensorOrientation = 90;
    private boolean torchOn, cameraFailed, denied, done, flashAvailable;
    private long lastDecodeAt;
    // v1.4.33 — THE ACTIVE-ARRAY PADDING LAW (the slight-vertical-stretch
    // corpse: buf=1920x1088 is stride-aligned; the ACTIVE image is
    // 1920x1080 — the cover/undo math that used 1088 carried a 0.74%
    // vertical aspect error). activeW/H hold the ACTIVE (scene) dims the
    // buffer carries; 0 = unknown (every pad factor degenerates to 1 and
    // the law no-ops). Read from SENSOR_INFO_ACTIVE_ARRAY_SIZE at
    // openCamera (clamped to the stream) + the stride-alignment fallback.
    private int activeW = 0, activeH = 0;

    // ------------------------------------------------------------ UI

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        Fx.theme(this);          // status-bar / nav-bar colors follow the skin
        // v1.4.35 — THE DATED MIGRATION (2026-11-30): the persisted QR
        // rotation offsets are DEAD — the angle is a pure function of the
        // live inputs now. Every qrUserOffset.* key (the v1.4.32-34 rotate
        // button's persisted taps, including the v1.4.31 seed's 270) and
        // every qrRotOffset.* key (the v1.4.31 conflated seed, already
        // unread since v1.4.32) is DELETED on this open. Migration note
        // dated 2026-11-30 — no later code path may read or write them.
        try { com.bolt.browser.util.Prefs.get(this).migrateQrOffsetsV1435(); }
        catch (Throwable ignored) {}
        // v1.4.36 — THE POSTURE LISTENER (the (b) fix, see the field docs at
        // postureDeg): gravity-rounded to the nearest 90 — the same rounding
        // the stock camera applies before it turns the preview. Fires the
        // re-apply only on a quarter-turn CHANGE (the transform is view work,
        // not a per-degree churn).
        try {
            postureListener = new OrientationEventListener(this,
                    android.hardware.SensorManager.SENSOR_DELAY_NORMAL) {
                @Override public void onOrientationChanged(int orientation) {
                    if (orientation == OrientationEventListener.ORIENTATION_UNKNOWN) return;
                    int p = (((orientation + 45) / 90 * 90) % 360 + 360) % 360;
                    if (p != postureDeg) {
                        postureDeg = p;
                        reapplyTransform();
                    }
                }
            };
        } catch (Throwable ignored) {}
        buildUi();
        if (ContextCompat.checkSelfPermission(this, Manifest.permission.CAMERA)
                != PackageManager.PERMISSION_GRANTED) {
            ActivityCompat.requestPermissions(this,
                    new String[]{Manifest.permission.CAMERA}, REQ_PERM);
        }
    }

    private void buildUi() {
        FrameLayout root = new FrameLayout(this);
        root.setBackgroundColor(0xFF000000);

        tvPreview = new TextureView(this);
        root.addView(tvPreview, new FrameLayout.LayoutParams(-1, -1));
        tvPreview.setSurfaceTextureListener(new TextureView.SurfaceTextureListener() {
            @Override public void onSurfaceTextureAvailable(SurfaceTexture st, int w, int h) {
                pinBuffer();
                openCamera();
                applyPreviewTransform(w, h);
            }
            @Override public void onSurfaceTextureSizeChanged(SurfaceTexture st, int w, int h) {
                applyPreviewTransform(w, h);
            }
            @Override public boolean onSurfaceTextureDestroyed(SurfaceTexture st) { return true; }
            // v1.4.27 — THE FIRST-DELIVERED-FRAME RE-DERIVE (the camera
            // bottom-half-black corpse): the surface may deliver its first
            // frame AFTER the transform was last computed (the camera
            // opened late, the buffer took the real producer size only
            // then, the view laid out after). Re-deriving the matrix on the
            // FIRST delivered frame — with the ACTUAL pinned buffer dims +
            // the CURRENT view dims — guarantees a delivered frame is
            // never shown under a stale transform.
            @Override public void onSurfaceTextureUpdated(SurfaceTexture st) {
                try {
                    // v1.4.31 — THE CALIBRATION CAPTURE: the posted test
                    // pattern's frame is the one measured frame the session
                    // gets before the camera starts repeating. Grab it,
                    // solve the implicit affine, then let the camera in.
                    if (calibArmed && !calibDone) {
                        calibArmed = false;
                        // v1.4.36 — THE PRODUCER READ BEFORE THE SOLVE: the
                        // measured-rotation leg (finishCalibration) needs the
                        // producer READ as its model input, and the pattern
                        // frame is often the session's FIRST frame — the old
                        // order probed the producer only AFTER calibration,
                        // so the read arrived late and the correction leg
                        // saw a stale 0. The capture below is the identity
                        // view, so the marker names the producer's TRUE
                        // effect; this read supplies its PREDICTED twin.
                        try {
                            st.getTransformMatrix(stMatrix);
                            int pr = extractProducerRotation(stMatrix);
                            if (pr != producerRot) producerRot = pr;
                        } catch (Throwable ignored) {}
                        if (finishCalibration()) {
                            reapplyTransform();
                            startRepeating();
                            return;
                        }
                        // solve failed: the bounded timeout arm (posted with
                        // the pattern) re-applies the table/fill undo and
                        // starts the repeating request
                        return;
                    }
                    // v1.4.30 — probe the producer transform on the FIRST
                    // delivered frame and after every re-pin (a freshly
                    // pinned buffer may carry a fresh producer transform)
                    if (probeProducer) {
                        probeProducer = false;
                        st.getTransformMatrix(stMatrix);
                        int pr = extractProducerRotation(stMatrix);
                        if (pr != producerRot) {
                            producerRot = pr;
                            applyPreviewTransform(tvPreview.getWidth(),
                                    tvPreview.getHeight());
                            return;
                        }
                    }
                    if (!firstFrameSeen) {
                        firstFrameSeen = true;
                        applyPreviewTransform(tvPreview.getWidth(), tvPreview.getHeight());
                    }
                } catch (Throwable ignored) {}
            }
        });

        addViewfinder(root);
        addTopBar(root);
        addBottomBar(root);

        // status-bar / nav-bar clearance without XML (API 24+); absolute
        // values — insets can re-fire, incremental padding would drift
        try {
            root.setOnApplyWindowInsetsListener((v, insets) -> {
                int top = 0, bottom = 0, left = 0, right = 0;
                if (android.os.Build.VERSION.SDK_INT >= 30) {
                    android.graphics.Insets si = insets.getInsets(WindowInsets.Type.statusBars());
                    android.graphics.Insets ni = insets.getInsets(WindowInsets.Type.navigationBars());
                    top = si.top; bottom = ni.bottom;
                    left = ni.left; right = ni.right;
                } else {
                    top = insets.getSystemWindowInsetTop();
                    bottom = insets.getSystemWindowInsetBottom();
                    left = insets.getSystemWindowInsetLeft();
                    right = insets.getSystemWindowInsetRight();
                }
                topBar.setPadding(Fx.dp(this, 10) + left, Fx.dp(this, 10) + top,
                        Fx.dp(this, 10) + right, 0);
                bottomBar.setPadding(Fx.dp(this, 18) + left, 0,
                        Fx.dp(this, 18) + right, Fx.dp(this, 16) + bottom);
                return insets;
            });
        } catch (Throwable ignored) {}

        setContentView(root);
    }

    /** the dimmed mask with a clear square hole + corner brackets + a
     *  sweeping scan line — plain Views only (no custom drawing, no
     *  PorterDuff CLEAR pitfalls on GPU layers). v1.3.89: the hole grew —
     *  the field said "the qr scanning area is too small"; 250dp became
     *  ~78% of the screen's short edge (capped 340dp), the sweet spot
     *  between a generous target and leaving mask room to aim. */
    private void addViewfinder(FrameLayout root) {
        android.util.DisplayMetrics dm = getResources().getDisplayMetrics();
        int shortEdge = Math.min(dm.widthPixels, dm.heightPixels);
        int hole = Math.min(Fx.dp(this, 340), (int) (shortEdge * 0.78f));
        int mask = 0x99000000;
        FrameLayout.LayoutParams hp = new FrameLayout.LayoutParams(hole, hole, Gravity.CENTER);

        // four dim rects framing the hole — sides span ONLY the hole's
        // vertical band so the dim layer never stacks (uniform 60% mask)
        View top = new View(this); top.setBackgroundColor(mask);
        root.addView(top, new FrameLayout.LayoutParams(-1, -2, Gravity.TOP));
        View bottom = new View(this); bottom.setBackgroundColor(mask);
        root.addView(bottom, new FrameLayout.LayoutParams(-1, -2, Gravity.BOTTOM));
        View left = new View(this); left.setBackgroundColor(mask);
        root.addView(left, new FrameLayout.LayoutParams(-2, -1, Gravity.TOP | Gravity.START));
        View right = new View(this); right.setBackgroundColor(mask);
        root.addView(right, new FrameLayout.LayoutParams(-2, -1, Gravity.TOP | Gravity.END));
        // a centered transparent spacer drives the four rects' sizes
        View center = new View(this);
        center.setBackgroundColor(0x00000000);
        root.addView(center, hp);
        center.addOnLayoutChangeListener((v, l, t, r, b, ol, ot, or2, ob) -> {
            try {
                FrameLayout.LayoutParams p;
                p = (FrameLayout.LayoutParams) top.getLayoutParams();
                p.height = Math.max(0, t);
                p = (FrameLayout.LayoutParams) bottom.getLayoutParams();
                p.height = Math.max(0, root.getHeight() - b);
                p.topMargin = b;
                p = (FrameLayout.LayoutParams) left.getLayoutParams();
                p.width = Math.max(0, l);
                p.height = b - t;
                p.topMargin = t;
                p = (FrameLayout.LayoutParams) right.getLayoutParams();
                p.width = Math.max(0, root.getWidth() - r);
                p.height = b - t;
                p.topMargin = t;
                top.requestLayout(); bottom.requestLayout();
                left.requestLayout(); right.requestLayout();
            } catch (Throwable ignored) {}
        });

        // corner bracket frame
        View frame = new View(this);
        android.graphics.drawable.GradientDrawable g =
                new android.graphics.drawable.GradientDrawable();
        g.setStroke(Fx.dp(this, 2), 0xE6FFFFFF);
        g.setCornerRadius(Fx.dp(this, 14));
        frame.setBackground(g);
        root.addView(frame, hp);

        // the sweeping scan line (accent) — centered on the hole, swept by
        // the animator's translationY
        scanLine = new View(this);
        android.graphics.drawable.GradientDrawable lg =
                new android.graphics.drawable.GradientDrawable();
        lg.setCornerRadius(Fx.dp(this, 2));
        lg.setColor(Fx.accent(this));
        scanLine.setBackground(lg);
        FrameLayout.LayoutParams slp = new FrameLayout.LayoutParams(
                hole - Fx.dp(this, 28), Fx.dp(this, 3), Gravity.CENTER);
        root.addView(scanLine, slp);
        try {
            scanAnim = android.animation.ValueAnimator.ofFloat(0f, 1f);
            scanAnim.setDuration(1400);
            scanAnim.setRepeatCount(android.animation.ValueAnimator.INFINITE);
            scanAnim.setRepeatMode(android.animation.ValueAnimator.REVERSE);
            scanAnim.addUpdateListener(a -> {
                float f = (float) a.getAnimatedValue();
                try {
                    scanLine.setTranslationY((f - 0.5f) * (hole - Fx.dp(this, 40)));
                } catch (Throwable ignored) {}
            });
            scanAnim.start();
        } catch (Throwable ignored) {}

        tvHint = new TextView(this);
        tvHint.setText(R.string.scan_qr_desc);
        tvHint.setTextColor(0xCCFFFFFF);
        tvHint.setTextSize(14);
        tvHint.setGravity(Gravity.CENTER);
        FrameLayout.LayoutParams hlp = new FrameLayout.LayoutParams(-2, -2,
                Gravity.CENTER_HORIZONTAL | Gravity.BOTTOM);
        hlp.bottomMargin = Fx.dp(this, 120);
        root.addView(tvHint, hlp);
    }

    private void addTopBar(FrameLayout root) {
        topBar = new LinearLayout(this);
        topBar.setOrientation(LinearLayout.HORIZONTAL);
        topBar.setGravity(Gravity.CENTER_VERTICAL);
        topBar.setPadding(Fx.dp(this, 10), Fx.dp(this, 10), Fx.dp(this, 10), 0);
        root.addView(topBar, new FrameLayout.LayoutParams(-1, -2, Gravity.TOP));

        ImageButton close = quietBtn(R.drawable.ic_close);
        close.setOnClickListener(v -> finish());
        topBar.addView(close, new LinearLayout.LayoutParams(-2, -2));

        TextView title = new TextView(this);
        title.setText(R.string.scan_qr);
        title.setTextColor(0xFFFFFFFF);
        title.setTextSize(17);
        title.setTypeface(Ui.medium());
        LinearLayout.LayoutParams tlp = new LinearLayout.LayoutParams(0, -2, 1f);
        tlp.leftMargin = Fx.dp(this, 8);
        topBar.addView(title, tlp);

        // v1.4.30 — THE ROTATION OVERRIDE (the rotation-input law): a
        // preview that still sits turned after the producer compensation
        // gets a bounded, PERSISTED user correction — tap shifts +90°,
        // long-press resets. The pill shows the live offset when non-zero.
        rotBadge = new TextView(this);
        rotBadge.setTextColor(0xFFFFFFFF);
        rotBadge.setTextSize(12);
        rotBadge.setTypeface(Ui.medium());
        android.graphics.drawable.GradientDrawable bg =
                new android.graphics.drawable.GradientDrawable();
        bg.setCornerRadius(Fx.dp(this, 10));
        bg.setColor(0x66FFFFFF);
        rotBadge.setBackground(bg);
        rotBadge.setPadding(Fx.dp(this, 8), Fx.dp(this, 3),
                Fx.dp(this, 8), Fx.dp(this, 3));
        rotBadge.setVisibility(View.GONE);
        LinearLayout.LayoutParams blp = new LinearLayout.LayoutParams(-2, -2);
        blp.rightMargin = Fx.dp(this, 8);
        topBar.addView(rotBadge, blp);

        ImageButton rot = quietBtn(R.drawable.ic_reload);
        rot.setContentDescription("Rotate preview");
        // v1.4.35 — THE SESSION-ONLY ROTATION OVERRIDE: tap shifts +90°,
        // long-press resets to 0 — IN MEMORY ONLY. The persisted offset is
        // deleted with the base-angle table (the v1.4.35 always-pure angle
        // law): a correction earned on this open never leaks into the next
        // one, where the live inputs (sensor/display/producer) already
        // answer the upright angle on their own.
        rot.setOnClickListener(v -> {
            userOffset = (userOffset + 90) % 360;
            Fx.toast(this, userOffset == 0
                    ? "Preview offset +90° (back to 0)"
                    : "Preview offset +" + userOffset + "° — long-press to reset");
            renderRotBadge();
            reapplyTransform();
        });
        rot.setOnLongClickListener(v -> {
            if (userOffset == 0) return false;
            userOffset = 0;
            Fx.toast(this, "Preview offset reset");
            renderRotBadge();
            reapplyTransform();
            return true;
        });
        topBar.addView(rot, new LinearLayout.LayoutParams(-2, -2));
    }

    /** v1.4.35 — the offset pill: visible only while the SESSION-ONLY
     *  offset is non-zero (nothing persists — the pill dies with the
     *  session together with the offset it names). */
    private void renderRotBadge() {
        if (rotBadge == null) return;
        if (userOffset == 0) {
            rotBadge.setVisibility(View.GONE);
        } else {
            rotBadge.setVisibility(View.VISIBLE);
            rotBadge.setText("+" + userOffset + "°");
        }
    }

    /** the display rotation in degrees for the CURRENT HOLD — v1.4.36: the
     *  posture listener's gravity-rounded angle mapped into the
     *  display-rotation convention (the portrait-locked activity's
     *  getRotation() is pinned at 0; the POSTURE is the honest display
     *  input, the (b) fix). */
    private int displayDegrees() {
        try {
            return com.bolt.browser.util.QrPreviewGeom.displayDegForPosture(postureDeg);
        } catch (Throwable t) {
            return 0;
        }
    }

    private void addBottomBar(FrameLayout root) {
        bottomBar = new LinearLayout(this);
        bottomBar.setOrientation(LinearLayout.VERTICAL);
        bottomBar.setGravity(Gravity.CENTER_HORIZONTAL);
        bottomBar.setPadding(Fx.dp(this, 18), 0, Fx.dp(this, 18), Fx.dp(this, 16));
        root.addView(bottomBar, new FrameLayout.LayoutParams(-1, -2, Gravity.BOTTOM));

        LinearLayout btns = new LinearLayout(this);
        btns.setOrientation(LinearLayout.HORIZONTAL);
        btns.setGravity(Gravity.CENTER);

        btnTorch = quietBtn(R.drawable.ic_sun);
        btnTorch.setOnClickListener(v -> {
            torchOn = !torchOn;
            btnTorch.getBackground().setAlpha(torchOn ? 255 : 90);
            startRepeating();
        });
        btnTorch.getBackground().setAlpha(90);
        btns.addView(btnTorch, new LinearLayout.LayoutParams(-2, -2));

        View space = new View(this);
        btns.addView(space, new LinearLayout.LayoutParams(Fx.dp(this, 18), 1));

        ImageButton gallery = quietBtn(R.drawable.ic_folder);
        gallery.setOnClickListener(v -> pickFromGallery());
        btns.addView(gallery, new LinearLayout.LayoutParams(-2, -2));

        bottomBar.addView(btns, new LinearLayout.LayoutParams(-2, -2));
    }

    private ImageButton quietBtn(int icon) {
        ImageButton b = new ImageButton(this);
        b.setImageResource(icon);
        b.setColorFilter(0xFFFFFFFF);
        android.graphics.drawable.GradientDrawable g =
                new android.graphics.drawable.GradientDrawable();
        g.setShape(android.graphics.drawable.GradientDrawable.OVAL);
        g.setColor(0x33FFFFFF);
        b.setBackground(g);
        int s = Fx.dp(this, 46);
        b.setLayoutParams(new ViewGroup.LayoutParams(s, s));
        b.setPadding(Fx.dp(this, 11), Fx.dp(this, 11), Fx.dp(this, 11), Fx.dp(this, 11));
        return b;
    }

    // ------------------------------------------------------------ lifecycle

    @Override
    protected void onResume() {
        super.onResume();
        done = false;
        startThread();
        if (tvPreview.isAvailable()) openCamera();
        // v1.4.35 — THE RESUME RE-APPLY: the camera REOPENS on every resume
        // (closeCamera in onPause), so the transform must land again
        // against the freshly pinned buffer — posted (a view op) and
        // bounded: a view not yet laid out reads 0x0 and the recipe
        // returns; the open path re-applies once the buffer re-pins.
        reapplyTransform();
        // v1.4.36 — the posture listener follows the camera lifecycle (a
        // paused scanner must not hold the sensor open)
        try { if (postureListener != null) postureListener.enable(); }
        catch (Throwable ignored) {}
    }

    @Override
    protected void onPause() {
        try { if (postureListener != null) postureListener.disable(); }
        catch (Throwable ignored) {}
        closeCamera();
        stopThread();
        super.onPause();
    }

    @Override
    protected void onDestroy() {
        if (scanAnim != null) try { scanAnim.cancel(); } catch (Throwable ignored) {}
        try { if (postureListener != null) postureListener.disable(); }
        catch (Throwable ignored) {}
        super.onDestroy();
    }

    private void startThread() {
        if (camThread == null) {
            camThread = new HandlerThread("bolt-qr-cam");
            camThread.start();
            camHandler = new Handler(camThread.getLooper());
        }
    }

    private void stopThread() {
        if (camThread == null) return;
        camThread.quitSafely();
        try { camThread.join(300); } catch (InterruptedException ignored) {}
        camThread = null;
        camHandler = null;
    }

    @Override
    public void onRequestPermissionsResult(int code, String[] perms, int[] results) {
        super.onRequestPermissionsResult(code, perms, results);
        if (code != REQ_PERM) return;
        if (results.length > 0 && results[0] == PackageManager.PERMISSION_GRANTED) {
            denied = false;
            if (tvPreview.isAvailable()) openCamera();
        } else {
            denied = true;
            tvHint.setText(R.string.qr_camera_denied);
        }
    }

    // ------------------------------------------------------------ camera

    private void openCamera() {
        if (done || denied || cameraFailed || camera != null || camHandler == null) return;
        // v1.4.31 — every camera open is a fresh measurement session
        // v1.4.34 — the retry budget is per-session too
        // v1.4.35 — and a fresh SESSION-ONLY user offset (the persisted
        // offset is gone; the rotate button's taps die with the session)
        calibDone = false;
        calibArmed = false;
        calibAttempts = 0;
        calibVerdict = null;
        userOffset = 0;
        undoMode = UNDO_MODE_APPLIED;
        // v1.4.36 — a fresh SESSION for the decode leg memory too: the last
        // session's winning leg (say greenness for a chess.com code) never
        // rides the next open's first frame.
        QrCore.resetLiveLegMemory();
        try {
            Diag.log(this, "qr open model=" + android.os.Build.MODEL
                    + " sensor=" + sensorOrientation
                    + " display=" + displayDegrees()
                    + " posture=" + postureDeg
                    + " theta=" + com.bolt.browser.util.QrPreviewGeom.thetaFor(
                            sensorOrientation, displayDegrees(), producerRot)
                    + " mode=" + undoMode);
        } catch (Throwable ignored) {}
        try {
            CameraManager cm = (CameraManager) getSystemService(Context.CAMERA_SERVICE);
            String id = null;
            String back = null;
            for (String c : cm.getCameraIdList()) {
                CameraCharacteristics ch = cm.getCameraCharacteristics(c);
                Integer facing = ch.get(CameraCharacteristics.LENS_FACING);
                if (back == null && facing != null
                        && facing == CameraCharacteristics.LENS_FACING_BACK) back = c;
                if (id == null) id = c;
            }
            if (back != null) id = back;
            CameraCharacteristics ch = cm.getCameraCharacteristics(id);
            Integer so = ch.get(CameraCharacteristics.SENSOR_ORIENTATION);
            if (so != null) sensorOrientation = so;
            flashAvailable = Boolean.TRUE.equals(
                    ch.get(CameraCharacteristics.FLASH_INFO_AVAILABLE));
            btnTorch.setVisibility(flashAvailable ? View.VISIBLE : View.GONE);
            StreamConfigurationMap map =
                    ch.get(CameraCharacteristics.SCALER_STREAM_CONFIGURATION_MAP);
            if (map == null) { cameraFailure(); return; }
            // v1.4.34 — THE 4:3 STREAM LAW: both streams prefer the
            // aspect-4:3 sizes under the 1920 cap — the decode plane
            // carries ~33% more vertical scene than the 16:9 pick at the
            // same long edge, and the preview and the decode plane now
            // frame the scene IDENTICALLY (the letterbox law makes the
            // preview show exactly what the decoder sees).
            previewSize = pickStream(Arrays.asList(map.getOutputSizes(SurfaceTexture.class)), 1920);
            Size yuv = pickStream(Arrays.asList(map.getOutputSizes(ImageFormat.YUV_420_888)), 1920);
            if (previewSize == null || yuv == null) { cameraFailure(); return; }
            // v1.4.33 — THE ACTIVE-ARRAY READ (the padding-compensation
            // input): the ACTIVE (scene) dims the buffer carries. The
            // characteristics may report the FULL sensor array (bigger than
            // any stream) — clamped to the stream dims it contributes
            // nothing and pad degenerates to 1.000; a HAL that reports the
            // stream-active crop lands directly. The stride-alignment
            // fallback below covers the field shape (buf 1920x1088 carries
            // a 1920x1080 16:9 scene — the 8 extra rows are allocation
            // padding, never scene).
            activeW = previewSize.getWidth();
            activeH = previewSize.getHeight();
            try {
                android.graphics.Rect aa = ch.get(
                        CameraCharacteristics.SENSOR_INFO_ACTIVE_ARRAY_SIZE);
                if (aa != null && aa.width() > 0 && aa.height() > 0) {
                    activeW = Math.min(aa.width(), previewSize.getWidth());
                    activeH = Math.min(aa.height(), previewSize.getHeight());
                }
            } catch (Throwable ignored) {}
            // v1.4.34 — the stride-alignment fallback grew the 4:3 leg (the
            // stream law serves 4:3 buffers now): a 1440x1088 buffer
            // carries a 1440x1080 scene the same way the 1920x1088 buffer
            // carried 1920x1080. The 16:9 leg rides first (unchanged), the
            // 4:3 leg second; both guards are stride-overhang shaped.
            int nine = Math.round(previewSize.getWidth() * 9f / 16f);
            int four = Math.round(previewSize.getWidth() * 3f / 4f);
            if (activeH >= previewSize.getHeight()) {
                int over = Math.max(16, previewSize.getHeight() / 32);
                if (previewSize.getHeight() > nine
                        && previewSize.getHeight() - nine <= over) {
                    activeH = nine;
                } else if (previewSize.getHeight() > four
                        && four >= 64
                        && previewSize.getHeight() - four <= over) {
                    activeH = four;
                }
            }
            if (activeW <= 0 || activeH <= 0
                    || activeW > previewSize.getWidth()
                    || activeH > previewSize.getHeight()) {
                activeW = 0; activeH = 0;   // junk guard: the law no-ops
            }
            try {
                Diag.log(this, "qr active " + previewSize.getWidth() + "x"
                        + previewSize.getHeight() + " active=" + activeW + "x" + activeH
                        + " pad=" + String.format(java.util.Locale.US, "%.3f",
                                padY(previewSize.getWidth(), previewSize.getHeight())));
            } catch (Throwable ignored) {}
            // v1.4.26 — pin + re-apply (the surface may already be live with
            // the 640x480 placeholder buffer)
            pinBuffer();
            reapplyTransform();

            yuvSize = yuv;
            reader = ImageReader.newInstance(yuv.getWidth(), yuv.getHeight(),
                    ImageFormat.YUV_420_888, 2);
            reader.setOnImageAvailableListener(this::onFrame, camHandler);

            if (ActivityCompat.checkSelfPermission(this, Manifest.permission.CAMERA)
                    != PackageManager.PERMISSION_GRANTED) return;
            cm.openCamera(id, new CameraDevice.StateCallback() {
                @Override public void onOpened(CameraDevice dev) {
                    camera = dev;
                    createSession();
                }
                @Override public void onDisconnected(CameraDevice dev) {
                    try { dev.close(); } catch (Throwable ignored) {}
                    if (camera == dev) camera = null;
                }
                @Override public void onError(CameraDevice dev, int error) { cameraFailure(); }
            }, camHandler);
        } catch (Throwable t) {
            cameraFailure();
        }
    }

    /** v1.3.37 — smallest size whose long edge is ≥ ~target (retired from
     *  the live path by v1.3.89, kept for reference/tests) */
    private Size pickSize(List<Size> sizes, int target) {
        try {
            Size best = null;
            for (Size s : sizes) {
                int longE = Math.max(s.getWidth(), s.getHeight());
                if (longE >= target / 2 && (best == null || longE < Math.max(
                        best.getWidth(), best.getHeight()))) best = s;
            }
            return best != null ? best : sizes.get(0);
        } catch (Throwable t) {
            return null;
        }
    }

    /** v1.3.89 — the BEST-QUALITY pick (the field: "make sure to give it
     *  the best camera quality available"): the LARGEST size whose long
     *  edge is ≤ cap (1920 — full HD; 4K preview buffers burn battery and
     *  bandwidth for zero decode gain, and some sensors only expose 4K in
     *  opaque formats). If every candidate exceeds the cap the SMALLEST
     *  wins (a 4K-only exotic beats a crash). Replaces the v1.3.37
     *  smallest-≥-target pick that ran 640-1280 lines: dense/small codes
     *  at arm's length were mush.
     *  v1.4.34 — RETIRED from the live path by the 4:3 stream law
     *  (pickStream below), kept for reference/tests exactly like
     *  pickSize above. */
    private Size pickLargest(List<Size> sizes, int cap) {
        try {
            Size best = null;
            for (Size s : sizes) {
                int longE = Math.max(s.getWidth(), s.getHeight());
                if (longE > cap) continue;
                if (best == null || longE > Math.max(best.getWidth(), best.getHeight())) best = s;
            }
            if (best == null) {
                for (Size s : sizes) {
                    int longE = Math.max(s.getWidth(), s.getHeight());
                    if (best == null || longE < Math.max(best.getWidth(), best.getHeight())) best = s;
                }
            }
            return best;
        } catch (Throwable t) {
            return null;
        }
    }

    /** v1.4.34 — PURE (gate-pinned): the 4:3 aspect test. LANDSCAPE-
     *  orientation agnostic (the larger over the smaller); true when the
     *  long/short ratio sits within 0.02 of 4/3 — the sensor-native photo
     *  aspect every consumer sensor exposes in several sizes. */
    static boolean isFourThree(int w, int h) {
        try {
            if (w <= 0 || h <= 0) return false;
            int lw = Math.max(w, h), lh = Math.min(w, h);
            double aspect = lw / (double) lh;
            return Math.abs(aspect - 4.0 / 3.0) <= 0.02;
        } catch (Throwable t) {
            return false;
        }
    }

    /** v1.4.34 — THE 4:3 STREAM LAW (the stream pick). Among the sizes
     *  whose long edge is ≤ cap, the aspect-4:3 candidates win (largest
     *  first): the decode plane carries ~33% more vertical scene than the
     *  16:9 pick at the same cap — a code held at chest height (below the
     *  16:9 frame's center band) lands IN the plane instead of under it —
     *  and the preview buffer joins the same aspect, so the letterbox law
     *  frames the preview EXACTLY like the decode plane. No 4:3 candidate
     *  (exotic sensors) → the old largest-≤cap pick; nothing ≤ the cap →
     *  the smallest overall (a 4K-only exotic beats a crash). */
    private Size pickStream(List<Size> sizes, int cap) {
        try {
            Size best43 = null, best = null;
            for (Size s : sizes) {
                int longE = Math.max(s.getWidth(), s.getHeight());
                if (longE > cap) continue;
                if (best == null || longE > Math.max(best.getWidth(), best.getHeight())) best = s;
                if (isFourThree(s.getWidth(), s.getHeight())
                        && (best43 == null
                                || longE > Math.max(best43.getWidth(), best43.getHeight()))) {
                    best43 = s;
                }
            }
            if (best43 != null) return best43;
            if (best != null) return best;
            Size smallest = null;
            for (Size s : sizes) {
                int longE = Math.max(s.getWidth(), s.getHeight());
                if (smallest == null || longE < Math.max(smallest.getWidth(), smallest.getHeight())) {
                    smallest = s;
                }
            }
            return smallest;
        } catch (Throwable t) {
            return null;
        }
    }

    /** v1.4.34 — PURE (gate-pinned): the stripe half-width of a calibration
     *  arm. Attempt 1 keeps the v1.4.31 geometry (span/128); attempt 2 (the
     *  convergence retry) draws 2.7x wider stripes — a soft scaler or a
     *  busy compositor merges the thin stripes into mush, the wide pattern
     *  survives blur. */
    static int stripeWidthFor(int span, int attempt) {
        return Math.max(2, span / (attempt >= 2 ? 48 : 128));
    }

    private void createSession() {
        if (camera == null || reader == null) return;
        try {
            // v1.4.26 — THE PIN: the buffer the Surface is about to be built
            // on is pinned to the ACTUAL camera preview size here (and the
            // transform re-applied against those dims once the session
            // configures — never against a stale placeholder)
            pinBuffer();
            SurfaceTexture st = tvPreview.getSurfaceTexture();
            if (st == null) return;
            previewSurface = new Surface(st);
            camera.createCaptureSession(Arrays.asList(previewSurface, reader.getSurface()),
                    new CameraCaptureSession.StateCallback() {
                        @Override public void onConfigured(CameraCaptureSession s) {
                            session = s;
                            // v1.4.31 — THE MEASURED-IMPLICIT SESSION GATE:
                            // calibrate FIRST (the pattern post + one frame),
                            // start the repeating request only after the
                            // calibration frame was captured (or the bounded
                            // timeout fell back) — no camera frame can
                            // overwrite the test pattern mid-measure.
                            if (armCalibration()) return;
                            reapplyTransform();
                            startRepeating();
                        }
                        @Override public void onConfigureFailed(CameraCaptureSession s) {
                            cameraFailure();
                        }
                    }, camHandler);
        } catch (Throwable t) {
            cameraFailure();
        }
    }

    // ------------------------------------------------------------ v1.4.31
    // THE MEASURED-IMPLICIT CALIBRATION (one pass per scan session)

    /** posts the stripe test pattern through the session's own preview
     *  Surface and arms the capture. The buffer is the REAL pinned camera
     *  size; the canvas maps 1:1 onto it. Runs on the camera handler after
     *  onConfigured, BEFORE startRepeating. v1.4.35 — DIAGNOSTIC ONLY: the
     *  measured solve is LOGGED (the read-back evidence) and never APPLIED
     *  — the undo is the always-fill law (see QrPreviewGeom), every open. */
    private boolean armCalibration() {
        try {
            undoMode = UNDO_MODE_APPLIED;   // v1.4.35 — always fill, every fresh arm
            calibDone = false;
            calibArmed = false;
            SurfaceTexture st = tvPreview.getSurfaceTexture();
            if (st == null || previewSurface == null || bufW <= 0 || bufH <= 0) return false;
            // v1.4.32 — THE IDENTITY RESET (the contaminated-solve corpse:
            // the v1.4.31 arm posted the pattern WITHOUT resetting the view
            // transform, so finishCalibration solved implicit∘A_current —
            // the "measured" undo re-introduced the very stretch it exists
            // to undo). The capture must see the view EXACTLY as the
            // implicit mapping leaves it: setTransform(identity) BEFORE the
            // pattern posts. Restored right after the solve (the ok path)
            // and on the 900ms timeout path below.
            try { tvPreview.post(() -> { try {
                tvPreview.setTransform(new Matrix());
            } catch (Throwable ignored) {} }); } catch (Throwable ignored) {}
            android.graphics.Canvas c = previewSurface.lockCanvas(null);
            if (c == null) return false;
            try {
                c.drawColor(0xFF000000);
                android.graphics.Paint red = new android.graphics.Paint();
                red.setColor(0xFFFF2222);
                // v1.4.34 — the convergence retry: attempt 2 draws the
                // stripes 2.7x wider (a soft scaler or a busy compositor
                // merges the thin stripes into mush; the wide pattern
                // survives blur)
                int sw = stripeWidthFor(bufW, calibAttempts + 1);
                for (int j = 1; j <= stripeCount(); j++) {
                    int x = stripePos(bufW, j);
                    c.drawRect(x - sw / 2f, 0, x + sw / 2f, bufH, red);
                }
                android.graphics.Paint green = new android.graphics.Paint();
                green.setColor(0xFF22DD22);
                int sh = stripeWidthFor(bufH, calibAttempts + 1);
                // green paints AFTER red — intersections read green, so a
                // scan line that happens to ride a red stripe still finds
                // the green bands crossing it
                for (int j = 1; j <= stripeCount(); j++) {
                    int y = stripePos(bufH, j);
                    c.drawRect(0, y - sh / 2f, bufW, y + sh / 2f, green);
                }
                // v1.4.36 — THE ASYMMETRY MARKER (the measured-rotation
                // leg's input, (c)): the stripe grid is centrosymmetric — a
                // 180-deg turn of the pattern maps the stripe set onto
                // ITSELF, so run forensics can never tell 90 from 270 and
                // the displayed quarter-turn was unmeasurable. One small
                // BLUE rectangle near the buffer's top-left corner breaks
                // the symmetry: the marker lands in exactly one view
                // quadrant under any quarter-turn (TL=0, TR=90, BR=180,
                // BL=270 — the identity calibration capture displays the
                // producer's TRUE effect). Blue is outside the red/green
                // run colors and the scan rows/cols (7/16, 8/16, 9/16)
                // never touch a corner blob, so the stripe bijection is
                // untouched.
                android.graphics.Paint blue = new android.graphics.Paint();
                blue.setColor(0xFF2255FF);
                int m = Math.max(12, bufW / 40);
                c.drawRect(bufW / 24f, bufH / 24f, bufW / 24f + m,
                        bufH / 24f + m, blue);
            } finally {
                try { previewSurface.unlockCanvasAndPost(c); } catch (Throwable ignored) {}
            }
            calibArmed = true;
            try {
                Diag.log(this, "qr calib arm buf=" + bufW + "x" + bufH
                        + " attempt=" + (calibAttempts + 1)
                        + " width=" + stripeWidthFor(bufW, calibAttempts + 1)
                        + " mode=" + undoMode);
            } catch (Throwable ignored) {}
            // bounded fallback: if the pattern frame never lands (compositor
            // busy, surface replaced) the table/fill mode + the camera win
            tvPreview.postDelayed(() -> {
                try {
                    if (!calibDone) {
                        calibArmed = false;
                        undoMode = UNDO_MODE_APPLIED;   // v1.4.35 — always fill
                        try {
                            Diag.log(this, "qr calib timeout mode=" + undoMode);
                        } catch (Throwable ignored) {}
                    }
                    // v1.4.32 — restore the REAL transform on the timeout
                    // path too (the identity capture transform must never
                    // outlive the calibration)
                    reapplyTransform();
                    if (session != null && camera != null && !cameraFailed) startRepeating();
                } catch (Throwable ignored) {}
            }, 900L);
            return true;
        } catch (Throwable t) {
            return false;
        }
    }

    /** the calibration frame arrived: read the view bitmap, locate the
     *  stripe runs, solve the implicit affine. UI thread (getBitmap).
     *  Returns true when the measured undo was stored.
     *  v1.4.34 — the convergence round: ONE swapped-axis scan rides the
     *  failure path (the producer-rotation evidence), the acceptance is
     *  the DUAL-PRIOR verdict, and one wider-stripe re-arm follows a
     *  failed solve. */
    private boolean finishCalibration() {
        float[] sx = null, sy = null;
        boolean solvable = false;
        try {
            int vw = tvPreview.getWidth(), vh = tvPreview.getHeight();
            if (vw <= 0 || vh <= 0) return false;
            // v1.4.32 — identity AGAIN right before the read (belt and
            // braces: the capture frame must be the implicit map alone —
            // if a stale transform rode the render, the acceptance below
            // rejects the solve down the chain instead of applying it)
            try { tvPreview.setTransform(new Matrix()); } catch (Throwable ignored) {}
            android.graphics.Bitmap b = tvPreview.getBitmap();
            if (b == null) return false;
            boolean ok = false;
            try {
                int[] px = new int[vw * vh];
                b.getPixels(px, 0, vw, 0, 0, vw, vh);
                // v1.4.34 — THE SWAP LEG: the standard scan looks for the
                // red verticals on ROWS and the green horizontals on
                // COLUMNS (the honest FILL/COVER implicit maps never
                // rotate). A HAL that bakes a rotation into the PRODUCER
                // transform shows the pattern TURNED — the standard scan
                // finds nothing and the calibration never converged on
                // such a device (the "strip 校准不收敛" corpse class). One
                // swapped-axis scan rides the failure path: a swapped
                // solve is never APPLIED (the per-axis undo cannot express
                // a cross-axis map) but it is LOGGED — the device
                // nominates itself for the table with a rotation note.
                int[] rx = findRunsRows(px, vw, vh, 1);
                int[] gy = findRunsCols(px, vw, vh, 2);
                if (rx == null || gy == null) {
                    int[] rx2 = findRunsCols(px, vw, vh, 1);
                    int[] gy2 = findRunsRows(px, vw, vh, 2);
                    if (rx2 != null && gy2 != null) {
                        float[] six = solveAxis(rx2, bufW, vh);
                        float[] siy = solveAxis(gy2, bufH, vw);
                        try {
                            Diag.log(this, "qr calib swap red=cols green=rows"
                                    + " ix=" + (six != null ? fmt(six[0]) : "-")
                                    + " iy=" + (siy != null ? fmt(siy[0]) : "-"));
                        } catch (Throwable ignored) {}
                    }
                }
                sx = rx != null ? solveAxis(rx, bufW, vw) : null;
                sy = gy != null ? solveAxis(gy, bufH, vh) : null;
                // v1.4.36 — THE MEASURED ROTATION LEG (the (c) fix): the
                // marker's displayed quadrant names the quarter-turn the
                // producer transform REALLY applied (the capture is the
                // identity view — FILL maps buffer quadrants to view
                // quadrants one-to-one, no rotation). A disagreement with
                // the producer READ is a per-device constant the JPEG
                // formula cannot see: it is measured here, persisted ONCE
                // per (model, sensor) — never re-guessed — and added to
                // every subsequent applied rotation. No measurement (no
                // marker visible): nothing persists, the pure formula
                // stands (the fallback law).
                try {
                    int arrival = markerArrival(px, vw, vh);
                    if (arrival >= 0) {
                        int corr = com.bolt.browser.util.QrPreviewGeom.rotCorrection(
                                arrival, producerRot);
                        try {
                            Diag.log(this, "qr rot arrival=" + arrival
                                    + " read=" + producerRot
                                    + " corr=" + corr);
                        } catch (Throwable ignored) {}
                        if (corr != 0) {
                            String rk = rotKey();
                            if (com.bolt.browser.util.Prefs.get(this).i(rk, -1) < 0) {
                                com.bolt.browser.util.Prefs.get(this).set(rk, corr);
                                try {
                                    Diag.log(this, "qr rot saved " + rk
                                            + " corr=" + corr);
                                } catch (Throwable ignored) {}
                            }
                        }
                    }
                } catch (Throwable ignored) {}
                // v1.4.32 — THE ACCEPTANCE GATE, v1.4.34 — THE DUAL-PRIOR
                // VERDICT: the solve is the MEASURED implicit; the gate
                // exists to reject CONTAMINATED captures, not to enforce
                // the chain prior's model. The solve is accepted when its
                // compound anisotropy sits in-window against EITHER
                // candidate model — the fill scales or the uniform-cover k
                // (both on the ACTIVE dims). The v1.4.32 single-prior gate
                // REJECTED an honest cover-implicit solve on every device
                // the table does not name (the 3.784x corpse class: the
                // solve read off-window against the fill prior and the
                // stretch shipped via the fill undo).
                if (sx != null && sy != null) {
                    solvable = true;
                    float fillX = vw / (float) awPrior();
                    float fillY = vh / (float) ahPrior();
                    float coverK = Math.max(vw / (float) awPrior(),
                                vh / (float) ahPrior());
                    calibVerdict = measuredVerdict(sx[0], sy[0],
                            fillX, fillY, coverK, coverK);
                    // v1.4.35 — THE SOLVE IS DIAG-ONLY: the stored
                    // calibIx/Iy/tx/ty feed the diag's agree= field (how
                    // close the always-fill undo sits to the device's real
                    // implicit) — undoMode NEVER becomes "measured" again
                    // (the always-fill law); calibDone only marks that a
                    // solve exists to read.
                    calibIx = sx[0]; calibTx = sx[1];
                    calibIy = sy[0]; calibTy = sy[1];
                    undoMode = UNDO_MODE_APPLIED;
                    calibDone = true;
                    ok = true;
                }
            } finally {
                try { b.recycle(); } catch (Throwable ignored) {}
            }
            try {
                Diag.log(this, ok
                        ? "qr calib ok mode=measured ix=" + fmt(calibIx) + " iy=" + fmt(calibIy)
                                + " verdict=" + calibVerdict
                        : "qr calib fail mode=" + undoMode
                                + " near=" + (solvable
                                        ? nearerPrior(sx[0], sy[0],
                                              vw / (float) awPrior(), vh / (float) ahPrior(),
                                              Math.max(vw / (float) awPrior(),
                                                      vh / (float) ahPrior()))
                                        : "none"));
            } catch (Throwable ignored) {}
            // v1.4.34 — THE CONVERGENCE RETRY: one re-arm with 2.7x wider
            // stripes when the first capture produced no solvable pair (or
            // a solve the acceptance rejected). The bounded 900ms timeout
            // still caps the round — the retry only re-posts the pattern;
            // if its frame lands after the timeout fired, the chain has
            // already taken over (the bounded-fallback structure is
            // unchanged).
            if (!ok && calibAttempts < 1 && calibRetryEligible(solvable, calibVerdict)) {
                calibAttempts++;
                try {
                    Diag.log(this, "qr calib retry attempt=" + (calibAttempts + 1)
                            + " width=" + stripeWidthFor(bufW, calibAttempts + 1));
                } catch (Throwable ignored) {}
                armCalibration();
            }
            return ok;
        } catch (Throwable t) {
            return false;
        }
    }

    /** v1.4.34 — the standard stripe-run scan: red verticals along the
     *  view rows (test 1) / green horizontals along the view columns
     *  (test 2), lines at 7/16, 9/16, 8/16 — the first line with ≥ 2 runs
     *  wins (the center-anchored-mapping geometry the v1.4.31 gate
     *  pins). */
    private static int[] findRunsRows(int[] px, int vw, int vh, int test) {
        int[] rows = {7 * vh / 16, 9 * vh / 16, 8 * vh / 16};
        for (int ry : rows) {
            if (ry < 0 || ry >= vh) continue;
            int[] r = scanRunsArgb(rowPixels(px, vw, vh, ry), vw, 1, true, test);
            if (r != null && r.length >= 2) return r;
        }
        return null;
    }

    private static int[] findRunsCols(int[] px, int vw, int vh, int test) {
        int[] cols = {7 * vw / 16, 9 * vw / 16, 8 * vw / 16};
        for (int cx : cols) {
            if (cx < 0 || cx >= vw) continue;
            int[] g = scanRunsArgb(colPixels(px, vw, vh, cx), 1, vh, false, test);
            if (g != null && g.length >= 2) return g;
        }
        return null;
    }

    /** v1.4.34 — PURE (gate-pinned): THE DUAL-PRIOR VERDICT. The measured
     *  solve is accepted when its compound anisotropy sits in the [0.98,
     *  1.02] window against EITHER candidate implicit model — the
     *  anisotropic fill scales or the uniform-cover k (measuredAcceptable
     *  carries the window). Returns the model the solve agreed with
     *  ("fill" | "cover"), or "reject" (a contaminated capture reads
     *  off-window against EVERY model). */
    static String measuredVerdict(float ix, float iy, float fillX, float fillY,
            float coverX, float coverY) {
        if (measuredAcceptable(ix, iy, fillX, fillY)) return "fill";
        if (measuredAcceptable(ix, iy, coverX, coverY)) return "cover";
        return "reject";
    }

    /** v1.4.34 — PURE (gate-pinned): the distance of a solve to one prior
     *  model — the compound anisotropy of the per-axis ratios; 1.000 =
     *  the solve agrees with the model, larger = further. */
    static float priorDistance(float ix, float iy, float px, float py) {
        try {
            if (!(px > 0f) || !(py > 0f)) return Float.MAX_VALUE;
            return compoundAnisotropy(ix / px, iy / py, 1f, 1f);
        } catch (Throwable t) {
            return Float.MAX_VALUE;
        }
    }

    /** v1.4.34 — PURE (gate-pinned): the NEARER prior of a REJECTED solve
     *  — the diag's near= field, the evidence that names which model the
     *  device's implicit resembles (the table-growth read-back; the cover
     *  model is uniform, one k). */
    static String nearerPrior(float ix, float iy, float fillX, float fillY, float coverK) {
        float df = priorDistance(ix, iy, fillX, fillY);
        float dc = priorDistance(ix, iy, coverK, coverK);
        return dc < df ? "cover" : "fill";
    }

    /** v1.4.34 — PURE (gate-pinned): the retry is eligible when the
     *  capture was CONVERGENCE-shaped: no solvable pair, or a solve the
     *  acceptance rejected. A missing bitmap (a destroyed surface) is
     *  not — nothing was measured. */
    static boolean calibRetryEligible(boolean solvable, String verdict) {
        return !solvable || "reject".equals(verdict);
    }

    /** one row of the raster as a fresh array (the scanner walks it as a
     *  1-row image). */
    private static int[] rowPixels(int[] px, int w, int h, int y) {
        int[] out = new int[w];
        if (y < 0 || y >= h) return out;
        System.arraycopy(px, y * w, out, 0, w);
        return out;
    }

    private static int[] colPixels(int[] px, int w, int h, int x) {
        int[] out = new int[h];
        if (x < 0 || x >= w) return out;
        for (int y = 0; y < h; y++) out[y] = px[y * w + x];
        return out;
    }

    private static String fmt(float v) {
        return String.format(java.util.Locale.US, "%.4f", v);
    }

    private void startRepeating() {
        if (session == null || camera == null) return;
        try {
            CaptureRequest.Builder b = camera.createCaptureRequest(CameraDevice.TEMPLATE_PREVIEW);
            b.addTarget(previewSurface);
            b.addTarget(reader.getSurface());
            // v1.3.89 — CONTINUOUS autofocus: the v1.3.37 session ran the
            // lens at whatever default the HAL chose (often fixed-focus-ish
            // passive), which softens close codes into mush. The picture
            // mode is the scanning contract: fast re-focus, tuned for still
            // subjects. Devices without AF silently ignore the key.
            try {
                b.set(CaptureRequest.CONTROL_AF_MODE,
                        CaptureRequest.CONTROL_AF_MODE_CONTINUOUS_PICTURE);
            } catch (Throwable ignored) {}
            if (flashAvailable) b.set(CaptureRequest.FLASH_MODE, torchOn
                    ? CaptureRequest.FLASH_MODE_TORCH : CaptureRequest.FLASH_MODE_OFF);
            session.setRepeatingRequest(b.build(), null, camHandler);
        } catch (Throwable t) {
            cameraFailure();
        }
    }

    private void closeCamera() {
        try {
            if (session != null) { session.close(); session = null; }
        } catch (Throwable ignored) {}
        try {
            if (camera != null) { camera.close(); camera = null; }
        } catch (Throwable ignored) {}
        try {
            if (reader != null) { reader.close(); reader = null; }
        } catch (Throwable ignored) {}
        previewSurface = null;
    }

    private void cameraFailure() {
        cameraFailed = true;
        closeCamera();
        runOnUiThread(() -> tvHint.setText(R.string.qr_camera_failed));
    }

    /** v1.4.26 — pin the SurfaceTexture buffer to the camera preview size
     *  (placeholder 640x480 until the camera opens) and remember the ACTUAL
     *  dims in bufW/bufH — the transform computes against what the buffer
     *  really is, never against a null guard. Producer-side call, safe off
     *  the UI thread. */
    private void pinBuffer() {
        try {
            SurfaceTexture st = tvPreview.getSurfaceTexture();
            if (st == null) return;
            bufW = previewSize != null ? previewSize.getWidth() : 640;
            bufH = previewSize != null ? previewSize.getHeight() : 480;
            st.setDefaultBufferSize(bufW, bufH);
            // v1.4.30 — a re-pinned buffer may carry a fresh producer
            // transform: re-probe on the next delivered frame
            probeProducer = true;
        } catch (Throwable ignored) {}
    }

    /** v1.4.30 — THE PRODUCER-ROTATION PROBE (PURE, probe-pinned by
     *  scripts/test_v1430.py across all four quarter-turns x both flip
     *  signs): reads the rotation a HAL bakes into the SurfaceTexture
     *  PRODUCER transform. getTransformMatrix() is what TextureView
     *  ALREADY applies internally when it draws — a rotation found there
     *  is part of the DISPLAYED content, so applyPreviewTransform must
     *  SUBTRACT it from theta, never add it again (the still-90°-off
     *  corpse). atan2(m[1], m[0]) is the screen-space rotation of the
     *  matrix, snapped to the nearest quarter-turn; the y-flip lives in
     *  m[5]/m[9] and its sign is DELIBERATELY ignored (every preview
     *  surface carries one — it is a flip, not a rotation). */
    static int extractProducerRotation(float[] m) {
        try {
            if (m == null || m.length < 16) return 0;
            double deg = Math.toDegrees(Math.atan2((double) m[1], (double) m[0]));
            if (Double.isNaN(deg)) return 0;
            int q = (int) Math.round(deg / 90.0);
            return ((q % 4) + 4) % 4 * 90;
        } catch (Throwable t) {
            return 0;
        }
    }

    /** v1.4.36 — PURE (gate-pinned): THE MARKER ARRIVAL. The calibration
     *  capture carries one small blue rectangle (the asymmetry marker);
     *  its displayed quadrant names the quarter-turn the producer transform
     *  REALLY applied (TL=0, TR=90, BR=180, BL=270 — a +90 CW turn moves
     *  the top-left corner to the top-right). Blue = b>=192, r<=96, g<=96
     *  (outside the red/green run colors). Returns the arrival quarter-turn,
     *  or -1 when no quadrant holds a trustworthy blob (the pattern never
     *  landed — the fallback law: nothing is measured, nothing persists).
     *  The runner-up quadrant must stay under half the winner's count — a
     *  marker straddling the center line is ambiguous and refused. */
    static int markerArrival(int[] px, int vw, int vh) {
        try {
            if (px == null || vw <= 0 || vh <= 0 || px.length < vw * vh) return -1;
            long tl = 0, tr = 0, br = 0, bl = 0;
            int midX = vw / 2, midY = vh / 2;
            for (int y = 0; y < vh; y++) {
                int row = y * vw;
                for (int x = 0; x < vw; x++) {
                    int c = px[row + x];
                    int r = (c >> 16) & 0xFF, g = (c >> 8) & 0xFF, b = c & 0xFF;
                    if (b >= 192 && r <= 96 && g <= 96) {
                        if (y < midY) { if (x < midX) tl++; else tr++; }
                        else          { if (x < midX) bl++; else br++; }
                    }
                }
            }
            long best = Math.max(Math.max(tl, tr), Math.max(br, bl));
            if (best < 16) return -1;   // no marker visible
            long second = 0;
            boolean bestSeen = false;
            for (long q : new long[]{tl, tr, br, bl}) {
                if (q == best && !bestSeen) {
                    bestSeen = true;      // ONE instance is the winner
                    continue;
                }
                if (q > second) second = q;
            }
            if (second * 2 >= best) return -1;   // ambiguous (straddles center)
            if (best == tl) return 0;
            if (best == tr) return 90;
            if (best == br) return 180;
            return 270;
        } catch (Throwable t) {
            return -1;
        }
    }

    /** v1.4.36 — the per-device measured-rotation persistence key (the
     *  (c) fix): one quarter-turn correction per (model, sensor), written
     *  ONCE by the marker leg, read by every applied transform. The
     *  model name rides the qr open diag already (nothing new is exposed). */
    private String rotKey() {
        return "qrMeasRot." + android.os.Build.MODEL + "." + sensorOrientation;
    }

    /** v1.4.36 — THE MEASURED CORRECTION (the (c) fix): the persisted
     *  quarter-turn from the marker leg, 0 when absent (the JPEG-orientation
     *  formula stands alone — the fallback law). Read per transform call:
     *  the first session that measures it writes the key mid-session and
     *  the very next re-apply rides it. */
    private int measuredRotCorr() {
        try {
            return com.bolt.browser.util.Prefs.get(this).i(rotKey(), 0);
        } catch (Throwable t) {
            return 0;
        }
    }

    // ------------------------------------------------------------ v1.4.31
    // THE MEASURED-IMPLICIT CALIBRATION — v1.4.35: DIAG-ONLY. The device
    // table + the guesswork chain are DELETED (dated note 2026-11-30):
    // COVER_UNDO_MODELS { "RMX2020" } and undoModeFor() seeded a WRONG
    // prior (the field device's implicit is the anisotropic FILL stretch,
    // not uniform cover) and the wrong prior drove the cover-undo that
    // painted the 252x540 strip; baseAngleFor()'s RMX2020->270 entry and
    // the persisted qrUserOffset.* offsets stacked guesses under the
    // producer flip and lost. v1.4.35: theta is a pure function of the
    // live inputs (QrPreviewGeom.thetaFor), the undo is ALWAYS
    // (bufW/viewW, bufH/viewH), and the stripe solver below only MEASURES
    // for the diag (the agree= read-back).

    /** v1.4.32 — PURE (gate-pinned): THE COMPOUND LINEAR ANISOTROPY — the
     *  x/y stretch ratio of the DISPLAYED map (assumed implicit ∘ undo ∘
     *  the recipe's linear part). The recipe's linear part (the uniform
     *  cover scale after a rotation) is isometric — the ratio rides
     *  diag(undo)∘diag(implicit) alone; 1.000 = square pixels. The old net=
     *  measured only the undo's own x/y ratio and could not see the corpse:
     *  the v1.4.30 configuration (anisotropic-fill undo on a device whose
     *  real implicit is uniform COVER) composes to 3.784 here — exactly
     *  the reported ~3.8x stretch; every self-consistent leg reads 1.000. */
    static float compoundAnisotropy(float impX, float impY, float undoX, float undoY) {
        try {
            float ax = undoX * impX, ay = undoY * impY;
            if (!(ax > 0f) || !(ay > 0f) || Float.isNaN(ax) || Float.isNaN(ay)) return 1f;
            return Math.max(ax, ay) / Math.min(ax, ay);
        } catch (Throwable t) {
            return 1f;
        }
    }

    /** v1.4.32 — PURE (gate-pinned): THE MEASURED-SOLVE ACCEPTANCE. The
     *  stripe solve is applied ONLY when its whole-pattern bijection passed
     *  (the caller holds that) AND the compound anisotropy of the solved
     *  undo against the chain prior's implicit sits within [0.98, 1.02].
     *  A capture that rode a stale non-identity transform (the
     *  contamination corpse) reads off-window and is rejected down the
     *  chain — never applied. */
    static boolean measuredAcceptable(float ix, float iy, float priorX, float priorY) {
        try {
            if (!(ix > 0f) || !(iy > 0f) || !(priorX > 0f) || !(priorY > 0f)) return false;
            float ax = priorX / ix, ay = priorY / iy;
            if (Float.isNaN(ax) || Float.isNaN(ay) || Float.isInfinite(ax)
                    || Float.isInfinite(ay)) return false;
            float r = Math.max(ax, ay) / Math.min(ax, ay);
            return r >= 0.98f && r <= 1.02f;
        } catch (Throwable t) {
            return false;
        }
    }

    /** v1.4.33 — PURE (gate-pinned): the padding factor of an axis — the
     *  buffer span over the ACTIVE (scene) span. 1.000 when no active dims
     *  are known (the law no-ops) or the axis carries no padding. The
     *  field corpse: buf 1920x1088 carries a 1920x1080 scene — the
     *  vertical factor is 1088/1080 = 1.00741, exactly the reported
     *  slight vertical stretch. */
    static float padFactor(int buf, int active) {
        try {
            if (buf <= 0 || active <= 0 || active > buf) return 1f;
            return buf / (float) active;
        } catch (Throwable t) {
            return 1f;
        }
    }

    /** the buffer's vertical padding factor for the CURRENT open session
     *  (the diag's pad= and the transform's compensation). */
    private float padY(int bw, int bh) {
        if (activeW <= 0 || activeH <= 0) return 1f;
        return padFactor(bh, activeH);
    }

    /** v1.4.33 — the ACTIVE (scene) dims the chain-prior composes against:
     *  the active read when known, the buffer dims otherwise. */
    private int awPrior() { return activeW > 0 ? activeW : bufW; }
    private int ahPrior() { return activeH > 0 ? activeH : bufH; }

    /** v1.4.31 — PURE (gate-compiled): the stripe test-pattern geometry.
     *  7 vertical stripes at bufW*j/8 and 7 horizontal stripes at bufH*j/8
     *  (j=1..7) — NOT just the quarters: under a uniform-COVER implicit
     *  mapping (exactly the devices this law exists for) the buffer's
     *  overflow axis is cropped and the quarter stripes fall OFF-view;
     *  the 1/8 grid guarantees a center-symmetric visible subset on any
     *  monotonic center-anchored mapping. */
    static int stripeCount() { return 7; }

    static int stripePos(int span, int j) {
        return Math.round(span * j / 8f);
    }

    /** v1.4.31 — PURE (gate-compiled): stripe-run centers from an ARGB
     *  raster. Walks alongX (x within the middle row) or y within the
     *  middle column. test 1 = red (r>=192, g<=96, b<=96), 2 = green
     *  (g>=192, r<=96, b<=96). Adjacent hits within 3 samples join; runs
     *  shorter than 2 samples drop. Returns ascending centers, null on
     *  nothing found. Center rows/columns only — a row inside a
     *  perpendicular stripe finds nothing there, which the multi-row
     *  caller absorbs. */
    static int[] scanRunsArgb(int[] argb, int w, int h, boolean alongX, int test) {
        try {
            if (argb == null || w <= 0 || h <= 0) return null;
            int len = alongX ? w : h;
            int mid = (alongX ? h : w) / 2;
            int[] raw = new int[64];
            int n = 0, runStart = -1, last = -10;
            for (int p = 0; p < len; p++) {
                int c = alongX ? argb[mid * w + p] : argb[p * w + mid];
                int r = (c >> 16) & 0xFF, g = (c >> 8) & 0xFF, b = c & 0xFF;
                boolean hit = (test == 1) ? (r >= 192 && g <= 96 && b <= 96)
                        : (g >= 192 && r <= 96 && b <= 96);
                if (hit) {
                    if (runStart < 0) runStart = p;
                    last = p;
                } else if (runStart >= 0 && p - last > 3) {
                    if (last - runStart >= 1 && n < raw.length) raw[n++] = (runStart + last) / 2;
                    runStart = -1;
                }
            }
            if (runStart >= 0 && last - runStart >= 1 && n < raw.length) raw[n++] = (runStart + last) / 2;
            if (n == 0) return null;
            int[] out = new int[n];
            System.arraycopy(raw, 0, out, 0, n);
            return out;
        } catch (Throwable t) {
            return null;
        }
    }

    /** v1.4.31 — PURE (gate-compiled): THE AXIS SOLVE. Stripes live at
     *  span*j/8 (j=1..7); a center-anchored mapping shows a CENTER-SYMMETRIC
     *  subset of them. From the detected run centers: uniform step d ->
     *  i = 8*d/span; the first visible stripe's index j1 follows from the
     *  symmetry around j=4; t = runs[0] - i*span*j1/8. Then the WHOLE
     *  pattern is predicted and bijected against the detection — any
     *  mismatch rejects the observation (a rotated or junk mapping lands
     *  in the fallback chain, never a wrong matrix). Returns {i, t} (view
     *  = i*buf + t) or null.
     *  Fills/cover/fit synthetic bitmaps solve exactly — probe-pinned by
     *  scripts/test_v1431.py section B. */
    static float[] solveAxis(int[] runs, int span, int viewLen) {
        try {
            if (runs == null || span <= 0 || viewLen <= 0) return null;
            int n = runs.length;
            if (n < 2 || n > stripeCount()) return null;
            for (int k = 1; k < n; k++) {
                if (runs[k] <= runs[k - 1]) return null;   // must ascend
            }
            double sum = 0;
            for (int k = 1; k < n; k++) sum += runs[k] - runs[k - 1];
            double d = sum / (n - 1);
            if (!(d > 0.5) || Double.isNaN(d)) return null;   // sub-pixel step = junk
            float i = (float) (8.0 * d / span);
            if (!(i > 0.01f) || !(i < 40f) || Float.isNaN(i) || Float.isInfinite(i)) return null;
            int j1 = (int) Math.ceil(4.0 - (n - 1) / 2.0);
            if (j1 < 1 || j1 + n - 1 > stripeCount()) return null;
            float t = runs[0] - i * span * j1 / 8f;
            // whole-pattern verification: every stripe predicted on-view
            // must match a detected run, and vice versa (bijection)
            float tol = Math.max(2f, viewLen / 64f);
            boolean[] matched = new boolean[n];
            int visible = 0;
            for (int j = 1; j <= stripeCount(); j++) {
                float p = i * span * j / 8f + t;
                if (p < -tol || p > viewLen + tol) continue;
                visible++;
                boolean hit = false;
                for (int k = 0; k < n; k++) {
                    if (!matched[k] && Math.abs(runs[k] - p) <= tol) { matched[k] = true; hit = true; break; }
                }
                if (!hit) return null;
            }
            if (visible != n) return null;
            for (boolean mm : matched) if (!mm) return null;
            return new float[]{i, t};
        } catch (Throwable t) {
            return null;
        }
    }

    /** v1.4.26 — re-apply the transform against the ACTUAL pinned buffer
     *  dims (a buffer-size change never fires onSurfaceTextureSizeChanged —
     *  only a view-size change does); posted to the UI thread because
     *  TextureView.setTransform is a view operation and this is called from
     *  the camera handler. */
    private void reapplyTransform() {
        try {
            runOnUiThread(() -> {
                try { applyPreviewTransform(tvPreview.getWidth(), tvPreview.getHeight()); }
                catch (Throwable ignored) {}
            });
        } catch (Throwable ignored) {}
    }

    /** v1.3.88 — the preview transform, FIXED. The v1.3.37 comment believed
     *  "preview streams are display-rotated by the framework" — that is
     *  camera1 setDisplayOrientation behavior; camera2 does NOT rotate, and
     *  portrait (ROTATION_0) applied NO transform at all, so the landscape
     *  sensor buffer was stretched onto the portrait TextureView — the field
     *  report: "QR scanning opens the camera with a squished view of the
     *  camera video". The transform is now the general recipe: rotate the
     *  buffer by (sensorOrientation - displayRotation + 360) % 360 (the
     *  classic JPEG-orientation formula — the angle that makes the image
     *  upright for how the device is held) and cover-scale so the
     *  upright content COVERS the view (aspect preserved, never squished).
     *  The YUV analysis path is untouched: ZXing infers rotation from the
     *  finder patterns, so raw sensor frames still decode as-is.
     *
     *  v1.4.29 — THE VIEW-SPACE FIX (the rotated-90° + part-of-the-screen
     *  + black-region corpse): TextureView.setTransform() transforms the
     *  VIEW's own local geometry — the buffer is ALREADY stretched to the
     *  view bounds by the implicit buffer-to-view stretch before the
     *  matrix sees it. The old matrix reasoned about raw BUFFER dimensions
     *  (it omitted the stretch-undo step), so the matrix that shipped was
     *  not the matrix the view applied: a buffer-space "fills the view"
     *  check could pass while the APPLIED matrix covered only part of the
     *  view (the reported 90° rotation + a large black lower region in
     *  portrait). The matrix is now computed in the coordinates the
     *  TextureView consumes:
     *    M = T(viewCenter) · S(cover) · R(theta) · T(-bufCenter) · S(bw/vw, bh/vh)
     *  — undo the implicit stretch (view coords -> buffer coords), run the
     *  cover recipe in buffer coords, center in the view. Uniform scale
     *  only (never squish), both axes covered, content centered.
     *
     *  v1.4.34 — THE LETTERBOX LAW: the recipe's final scale is the
     *  LETTERBOX scale (min, fit + centered) — the whole upright scene is
     *  visible, aspect-true, nothing cropped; the preview and the decode
     *  plane frame the scene identically (the 4:3 stream law feeds both
     *  the same aspect). The fills assertion inverted to the fits
     *  assertion.
     *
     *  v1.4.35 — THE ALWAYS-FILL LAW (the 252x540-strip corpse): the undo
     *  is (bufW/viewW, bufH/viewH) ALWAYS — the exact inverse of
     *  TextureView's implicit anisotropic FILL stretch — and theta is the
     *  pure (sensor - display - producerRot) function with the
     *  session-only button offset on top. The measured->table->fill
     *  guesswork chain is deleted from the APPLIED path (diagram above);
     *  the full display chain is pinned by QrPreviewGeom + the V2 gate
     *  (scripts/test_v1435.py): producer=0/90/180/270 at the field's
     *  view=720x1544 buf=1600x1200 sensor=90 must read content=720x960,
     *  chain anisotropy 1.000, upright, at every producer quarter-turn. */
    private void applyPreviewTransform(int viewW, int viewH) {
        if (viewW == 0 || viewH == 0) return;
        try {
            // v1.4.35 — THE PURE ANGLE (the always-pure law, see
            // QrPreviewGeom): theta = (sensor - display - producerRot
            // + 360) % 360, the SESSION-ONLY button offset adds last. NO
            // base-angle table, NO persisted offset — the v1.4.32-34
            // additive stack (base + persistedOffset + producer) was
            // unstable under the producer flip and stacked guesses on
            // guesses; the field corpse (theta 0<->270 under a producer
            // 0<->270 flip, the 252x540 strip) is exactly that stack.
            int degrees = displayDegrees();
            // v1.4.36 — THE PURE ANGLE + THE MEASURED CORRECTION: theta is
            // the v1.4.35 pure function of the live inputs (sensor, display,
            // producerRot) with the session-only button offset; on top rides
            // the MEASURED per-device quarter-turn (the marker leg's
            // persisted correction) — the only per-device constant the law
            // allows, earned once by a real measurement, never guessed.
            int theta = com.bolt.browser.util.QrPreviewGeom.thetaFor(
                    sensorOrientation, degrees, producerRot, userOffset);
            int rotCorr = measuredRotCorr();
            int thetaApplied = (((theta + rotCorr) % 360) + 360) % 360;
            renderRotBadge();
            // v1.4.26 — the ACTUAL pinned buffer dims (the 640x480 pre-open
            // placeholder made the old previewSize-null early return leave
            // the view UNTRANSFORMED forever — the race); the recipe is the
            // v1.3.88 general one: rotate by the JPEG-orientation angle, then
            // scale the upright content, centered.
            // v1.4.33 — THE ACTIVE-ARRAY PADDING LAW: the cover/undo math
            // rides the ACTIVE (scene) dims — the buffer's stride-aligned
            // overhang (1088 for a 1920x1080 scene) is never scene, and
            // math that used it carried the 0.74% vertical aspect error the
            // field reported. Unknown active dims degenerate to the buffer.
            float bw = bufW;
            float bh = bufH;
            float aw = activeW > 0 ? activeW : bw;
            float ah = activeH > 0 ? activeH : bh;
            // upright content dimensions after the rotation (ACTIVE dims).
            // v1.4.36 — THE NET ROTATION LAW (the (a) fix): the dims ride
            // the DISPLAYED rotation — producerRot + theta — never theta
            // alone: theta drops the producer's baked turn, the dims
            // mis-swap on half the quarter-turns (the producer=270 corpse:
            // theta=180, no swap, the 720x540 box / the ~540x720 strip).
            // netDisplayed(producer, theta) == sensor - display (+user) on
            // the honest formula — the stable full-width 720x960 upright
            // frame for EVERY producer quarter-turn.
            float[] upright = com.bolt.browser.util.QrPreviewGeom.uprightDims(
                    Math.round(aw), Math.round(ah),
                    com.bolt.browser.util.QrPreviewGeom.netDisplayed(producerRot, theta));
            float uw = upright[0], uh = upright[1];
            // v1.4.34 — THE LETTERBOX LAW: the letterbox scale — fit the
            // view, keep the aspect, CENTER the whole upright scene
            // (uniform bars on the overflow axis). The cover crop (the
            // v1.3.88 recipe) hid the overflow axis: the preview showed a
            // CROP of the scene the YUV plane fully carries, so a code at
            // the preview's edge could decode while invisible — the
            // preview and the decode plane disagreed about what is on
            // screen. min() shows every pixel the sensor delivers,
            // aspect-true, centered — and on a buffer/view aspect match it
            // degenerates to the exact cover numbers.
            float s = com.bolt.browser.util.QrPreviewGeom.letterboxScale(
                    uw, uh, viewW, viewH);
            // v1.4.27 — the re-pin ladder. v1.4.34 — THE LETTERBOX
            // ASSERTION: the scaled content FITS WITHIN both axes (cover's
            // fills-both-axes inverted — a stale/mismatched buffer dims
            // pair breaks it the same way, and the one-shot re-pin + the
            // MISMATCH mark keep naming it).
            boolean fits = uw * s <= viewW + 1f && uh * s <= viewH + 1f;
            if (!fits && !pinRetried) {
                pinRetried = true;
                try { pinBuffer(); } catch (Throwable ignored) {}
                try { Diag.log(this, "qr preview re-pin view=" + viewW + "x" + viewH +
                        " buf=" + bufW + "x" + bufH + " sensor=" + sensorOrientation +
                        " theta=" + theta); } catch (Throwable ignored) {}
                applyPreviewTransform(viewW, viewH);
                return;
            }
            // v1.4.29 — THE VIEW-SPACE MATRIX (the buffer-space corpse):
            // setTransform() consumes view-local geometry whose content is
            // the buffer ALREADY mapped to the view bounds by the IMPLICIT
            // buffer->view mapping, so the first ops map view coords BACK
            // to buffer coords; then the classic recipe runs in buffer
            // coords and centers in the view.
            // v1.4.35 — THE ALWAYS-FILL UNDO (the field corpse): the undo
            // is (bufW/viewW, bufH/viewH) ALWAYS — the exact per-axis
            // inverse of TextureView's implicit FILL stretch. The v1.4.31
            // -34 chain (measured -> table -> fill) is deleted from the
            // APPLIED path: the table's cover-undo was a WRONG prior on
            // the field device (mode=table on a FILL device = the
            // 252x540 strip), the measured solve raced a calibration
            // timeout, and the persisted offset corrected the wrong prior
            // into a second wrong state. The always-fill undo composes
            // with the FILL implicit to exactly 1.000 on EVERY device
            // (chainAnisotropy below); the stripe calibration survives as
            // the diag-only read-back (agree=).
            float[] undo = com.bolt.browser.util.QrPreviewGeom.undoFill(
                    Math.round(bw), Math.round(bh), viewW, viewH);
            float undoSx = undo != null ? undo[0] : 1f;
            float undoSy = undo != null ? undo[1] : 1f;
            Matrix matrix = new Matrix();
            matrix.postScale(undoSx, undoSy);   // undo the implicit buffer->view stretch (FILL) — ALWAYS
            undoMode = UNDO_MODE_APPLIED;
            // v1.4.33 — THE PADDING COMPENSATION (after the undo op, per
            // the active-array law): the undo op above leaves BUFFER
            // coordinates; the scene occupies only the ACTIVE region
            // (1920x1080 of the 1920x1088 buffer). postScale(buf/active)
            // maps buffer coords to SCENE coords — the 0.74% vertical
            // aspect error the field reported is exactly the factor this
            // cancels. activeW/H == 0 (unknown) degenerates to identity.
            float padX = padFactor(bufW, activeW);
            float padYf = padFactor(bufH, activeH);
            if (padX != 1f || padYf != 1f) matrix.postScale(padX, padYf);
            matrix.postTranslate(-aw / 2f, -ah / 2f);   // scene center -> origin
            matrix.postRotate(thetaApplied);             // upright (the model theta + the measured correction)
            matrix.postScale(s, s);                      // letterbox (fit + centered)
            matrix.postTranslate(viewW / 2f, viewH / 2f);// center in the view
            tvPreview.setTransform(matrix);
            // v1.4.27 — THE READABLE RESIDUAL. No URLs, no tokens, nothing
            // device-identifying rides this line.
            try {
                // v1.4.35 — the line DROPPED base= and offset= (deleted
                // with the table and the persisted offset) and grew user=
                // (the session-only button offset). net= is the HONEST
                // agreement number when the diag calibration solved the
                // device's real implicit: compound(measured implicit,
                // APPLIED always-fill undo incl. the padding compensation).
                // On a true-FILL device the always-fill undo reads
                // net=1.000; a cover-implicit device reads its cover k —
                // the number that NOMINATES the next law change, applied
                // nowhere. 1.000 = square pixels under the model.
                String agree;
                if (calibDone && calibIx > 0f) {
                    float net = compoundAnisotropy(calibIx, calibIy,
                            undoSx * padFactor(bufW, activeW),
                            undoSy * padFactor(bufH, activeH));
                    agree = "net=" + String.format(java.util.Locale.US, "%.3f", net);
                } else {
                    agree = "agree=unknown";
                }
                Diag.log(this, "qr preview view=" + viewW + "x" + viewH +
                        " buf=" + Math.round(bw) + "x" + Math.round(bh) +
                        " active=" + Math.round(aw) + "x" + Math.round(ah) +
                        " pad=" + String.format(java.util.Locale.US, "%.3f",
                                Math.max(padFactor(bufW, activeW),
                                        padFactor(bufH, activeH))) +
                        " sensor=" + sensorOrientation + " display=" + degrees +
                        " posture=" + postureDeg +
                        " producer=" + producerRot + " user=" + userOffset +
                        " theta=" + thetaApplied +
                        " netRot=" + com.bolt.browser.util.QrPreviewGeom.netDisplayed(producerRot, theta) +
                        " rotCorr=" + rotCorr +
                        " content=" + Math.round(uw * s) + "x" + Math.round(uh * s) +
                        " scale=" + String.format(java.util.Locale.US, "%.3f", s) +
                        " mode=" + undoMode +
                        " " + agree +
                        (fits ? "" : " MISMATCH"));
            } catch (Throwable ignored) {}
        } catch (Throwable ignored) {}
    }

    // ------------------------------------------------------------ decode

    /** v1.4.36 — the lazy U/V source over the reused half-res buffers (the
     *  plane-reuse law): the extraction rides the FIRST U/V-dependent leg
     *  only — plain frames never pay it (the budget law). Extracted once
     *  per frame; the executor caches the result across legs. */
    private QrCore.UvSource uvSource(final Image im) {
        return new QrCore.UvSource() {
            private boolean done = false;
            @Override public byte[] u() {
                extractUv(im);
                return uBuf;
            }
            @Override public byte[] v() {
                extractUv(im);
                return vBuf;
            }
            @Override public int cw() { return (im.getWidth() + 1) / 2; }
            @Override public int ch() { return (im.getHeight() + 1) / 2; }
            private void extractUv(Image im2) {
                if (done) return;
                done = true;
                try {
                    Image.Plane pu = im2.getPlanes()[1];
                    Image.Plane pv = im2.getPlanes()[2];
                    int cw = (im2.getWidth() + 1) / 2, ch = (im2.getHeight() + 1) / 2;
                    if (uBuf == null || uBuf.length < cw * ch) uBuf = new byte[cw * ch];
                    if (vBuf == null || vBuf.length < cw * ch) vBuf = new byte[cw * ch];
                    destridePlane(pu, uBuf, cw, ch);
                    destridePlane(pv, vBuf, cw, ch);
                } catch (Throwable ignored) {}
            }
        };
    }

    /** v1.4.36 — THE PER-LEG MS DIAG: the executed plan + the per-leg ms +
     *  the winner. Logs on the WIN and every 8th miss (the no-spam law —
     *  no URLs, no tokens, no device identity rides the line). */
    private long missLogAt = 0;

    private void logLegs(boolean win) {
        try {
            int[] plan = QrCore.lastPlan;
            long[] ms = QrCore.lastLegMs;
            if (plan == null || plan.length == 0) return;
            long total = 0;
            StringBuilder p = new StringBuilder();
            StringBuilder m = new StringBuilder();
            for (int i = 0; i < plan.length; i++) {
                if (i > 0) { p.append(','); m.append('/'); }
                p.append(QrCore.legName(plan[i]));
                m.append(ms != null && i < ms.length ? ms[i] : -1);
                total += ms != null && i < ms.length ? ms[i] : 0;
            }
            String line = "qr legs plan=" + p + " winner="
                    + (win && QrCore.lastWinningLeg >= 0
                            ? QrCore.legName(QrCore.lastWinningLeg) : "none")
                    + " ms=" + m + " total=" + total;
            if (win) Diag.log(this, line);
            else if (SystemClock.uptimeMillis() - missLogAt > 2000) {
                missLogAt = SystemClock.uptimeMillis();
                Diag.log(this, line);
            }
        } catch (Throwable ignored) {}
    }

    private void onFrame(ImageReader r) {
        if (done || yuvSize == null) { Image skip = r.acquireLatestImage();
            if (skip != null) try { skip.close(); } catch (Throwable ignored) {} return; }
        Image im = null;
        try {
            long now = SystemClock.uptimeMillis();
            im = r.acquireLatestImage();
            if (im == null || im.getFormat() != ImageFormat.YUV_420_888) return;
            if (now - lastDecodeAt < 250) return;     // 4 decodes/sec max
            lastDecodeAt = now;
            byte[] y = yPlane(im);
            // v1.4.36 — THE LIVE LEG PLAN (the chess.com-slow corpse): the
            // whole leg kit is ONE orchestrated entry now — the session
            // memory rides first, plain+invert second, then the SPREAD
            // BRANCH: a colored code (chroma spread >= 8) JUMPS STRAIGHT to
            // the greenness leg and skips the full-res closing/quarter on
            // colored frames; a gray scene keeps the classic order. The
            // U/V extraction is LAZY (the budget law — the plain frames
            // that exit on leg one never pay it), the winner feeds the
            // session memory, every leg is timed for the qr legs diag.
            String text = QrCore.decodeLiveFrame(y, im.getWidth(),
                    im.getHeight(), uvSource(im));
            logLegs(text != null && !text.trim().isEmpty());
            if (text != null && !text.trim().isEmpty()) deliver(text.trim());
        } catch (Throwable ignored) {
        } finally {
            if (im != null) try { im.close(); } catch (Throwable ignored) {}
        }
    }

    /** the Y plane de-strided into a tight w*h buffer (rowStride can exceed
     *  width; some devices also use pixelStride > 1 — handled). v1.3.89: the
     *  buffer is REUSED across frames — at 1920-wide YUV the old per-frame
     *  allocation was ~2 MB x 4/s of pure GC churn on the camera thread. */
    private static byte[] yBuf = null;

    private static byte[] yPlane(Image im) {
        Image.Plane p = im.getPlanes()[0];
        ByteBuffer buf = p.getBuffer();
        int w = im.getWidth(), h = im.getHeight();
        int rs = p.getRowStride(), ps = p.getPixelStride();
        if (yBuf == null || yBuf.length < w * h) yBuf = new byte[w * h];
        byte[] out = yBuf;
        int cap = buf.capacity();
        if (ps == 1) {
            for (int row = 0; row < h; row++) {
                int off = row * rs;
                if (off >= cap) break;
                int len = Math.min(w, cap - off);
                buf.position(off);
                buf.get(out, row * w, len);
            }
        } else {
            for (int row = 0; row < h; row++) {
                for (int col = 0; col < w; col++) {
                    int idx = row * rs + col * ps;
                    if (idx >= cap) break;
                    out[row * w + col] = buf.get(idx);
                }
            }
        }
        return out;
    }

    // v1.4.32 — the chroma leg's reused half-res planes (the plane-reuse
    // law: allocated once, grown only when a bigger frame arrives — the
    // failure-leg extraction never churns GC on the camera thread).
    private static byte[] uBuf = null, vBuf = null;

    /** v1.4.32 — de-stride one YUV plane (rowStride can exceed width;
     *  pixelStride > 1 handled) into a tight w*h buffer. Shared by the
     *  U/V failure-leg extraction. */
    private static void destridePlane(Image.Plane p, byte[] out, int w, int h) {
        ByteBuffer buf = p.getBuffer();
        int rs = p.getRowStride(), ps = p.getPixelStride();
        int cap = buf.capacity();
        if (ps == 1) {
            for (int row = 0; row < h; row++) {
                int off = row * rs;
                if (off >= cap) break;
                int len = Math.min(w, cap - off);
                buf.position(off);
                buf.get(out, row * w, len);
            }
        } else {
            for (int row = 0; row < h; row++) {
                for (int col = 0; col < w; col++) {
                    int idx = row * rs + col * ps;
                    if (idx >= cap) break;
                    out[row * w + col] = buf.get(idx);
                }
            }
        }
    }

    private void deliver(String text) {
        runOnUiThread(() -> {
            if (done || isFinishing()) return;
            done = true;
            try {
                tvPreview.performHapticFeedback(HapticFeedbackConstants.VIRTUAL_KEY);
            } catch (Throwable ignored) {}
            Intent out = new Intent();
            out.putExtra(EXTRA_TEXT, text);
            setResult(RESULT_OK, out);
            finish();
        });
    }

    // ------------------------------------------------------------ gallery fallback

    private void pickFromGallery() {
        try {
            Intent i = new Intent(Intent.ACTION_GET_CONTENT);
            i.addCategory(Intent.CATEGORY_OPENABLE);
            i.setType("image/*");
            startActivityForResult(Intent.createChooser(i, getString(R.string.qr_from_gallery)),
                    REQ_GALLERY);
        } catch (Throwable t) {
            Fx.toast(this, getString(R.string.qr_not_found));
        }
    }

    @Override
    protected void onActivityResult(int requestCode, int resultCode, Intent data) {
        super.onActivityResult(requestCode, resultCode, data);
        if (requestCode != REQ_GALLERY || resultCode != RESULT_OK
                || data == null || data.getData() == null) return;
        new Thread(() -> {
            final String text = Qr.decodeUri(this, data.getData(), 2000);
            runOnUiThread(() -> {
                if (text != null && !text.trim().isEmpty()) deliver(text.trim());
                else Fx.toast(this, getString(R.string.qr_not_found));
            });
        }, "bolt-qr-gallery").start();
    }
}
