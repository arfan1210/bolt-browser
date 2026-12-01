package com.bolt.browser.ui;

import android.Manifest;
import android.content.Intent;
import android.content.pm.PackageManager;
import android.os.Bundle;
import android.os.SystemClock;
import android.view.Gravity;
import android.view.HapticFeedbackConstants;
import android.view.Surface;
import android.view.View;
import android.view.ViewGroup;
import android.view.WindowInsets;
import android.widget.FrameLayout;
import android.widget.ImageButton;
import android.widget.LinearLayout;
import android.widget.TextView;

import androidx.appcompat.app.AppCompatActivity;
import androidx.camera.core.Camera;
import androidx.camera.core.CameraControl;
import androidx.camera.core.CameraSelector;
import androidx.camera.core.ImageAnalysis;
import androidx.camera.core.ImageProxy;
import androidx.camera.core.Preview;
import androidx.camera.core.resolutionselector.AspectRatioStrategy;
import androidx.camera.core.resolutionselector.ResolutionSelector;
import androidx.camera.core.resolutionselector.ResolutionStrategy;
import androidx.camera.lifecycle.ProcessCameraProvider;
import androidx.camera.view.PreviewView;
import androidx.core.app.ActivityCompat;
import androidx.core.content.ContextCompat;

import com.bolt.browser.R;
import com.bolt.browser.util.Diag;
import com.bolt.browser.util.Fx;
import com.bolt.browser.util.Qr;
import com.bolt.browser.util.QrCore;
import com.bolt.browser.util.Ui;

import com.google.common.util.concurrent.ListenableFuture;

import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.atomic.AtomicBoolean;

/**
 * v1.4.37 — THE SCANNER'S PROVEN ENGINE (P1/P3/P4): the hand-rolled
 * Camera2 transform stack is GONE from the live path, replaced by
 * androidx.camera (CameraX). Dated 2026-12-01.
 *
 * THE CORPSE (four releases of field evidence): Bolt's own geometry — the
 * producer probe, the stripe calibration, the asymmetry-marker leg, the
 * qrMeasRot.* persistence, the undo modes, the base-angle table — sat on
 * top of TWO contracts this HAL (RMX2020) keeps breaking. (1) The
 * SurfaceTexture producer transform LIES: the field device's read says
 * 270 while the pixels carry no extra turn, so every pure-formula angle
 * landed 90 deg CW (the v1.4.36 screenshot A vs the stock camera's
 * screenshot B — same scene, held vertical, letterbox correct, scene
 * turned). (2) The measured correction that was supposed to catch exactly
 * this NEVER MEASURED: the stripe-pattern capture dies on this HAL's
 * compositor ("qr calib arm ... attempt=1" then "qr calib timeout", never
 * an attempt=2) — qrMeasRot.* was never written, the correction never
 * applied, and the posture law rotated on top of the wrong base angle.
 * Guessing deeper was the corpse's shape, not its cure.
 *
 * THE REPLACEMENT — Google's own engine, never re-invented:
 *   - Preview (bound to a PreviewView, FIT_CENTER) OWNS the display
 *     transform. CameraX handles every HAL/producer quirk internally and
 *     re-transforms on configuration change — the letterbox law (the full
 *     upright 4:3 scene visible, aspect-true, black bars, no crop, no
 *     zoom) falls out of the scale type instead of a hand-built matrix.
 *   - ImageAnalysis supplies YUV frames with a truthful rotationDegrees
 *     per frame (ImageInfo). That angle feeds the decode: the plane is
 *     rotated upright before the QrCore legs run (P4 — held vertical is
 *     upright on first open with ZERO taps and NO persisted correction;
 *     turning the phone follows at frame rate because the transform is
 *     fixed and the PHYSICAL scene rotates in view of the lens — the
 *     stock-camera behavior).
 *   - Decode is DECOUPLED from capture (P2c/P3): the analyzer callback
 *     copies Y (+ the U/V snapshots) into REUSED buffers, closes the
 *     ImageProxy IMMEDIATELY (the pipeline never waits on decode), and
 *     the legs run on a dedicated single-thread executor. A one-snapshot
 *     guard drops frames while the previous snapshot decodes —
 *     STRATEGY_KEEP_ONLY_LATEST semantics implemented by hand, so no
 *     frame queue can back up (the CameraX equivalent of the old
 *     "ImageReader maxImages 3" cap, and the reason the preview stops
 *     feeling like a button-phone camera).
 *
 * KEPT UNCHANGED (the task's keep list): the portrait-locked UI, the
 * viewfinder bracket + scan line, torch, the gallery fallback, ALL
 * existing QrCore decode legs. The session-only rotate button stays as
 * the escape hatch — under CameraX it shifts the use cases' target
 * rotation a quarter-turn (the transform re-derives; still in-memory
 * only, nothing persists). QrPreviewGeom is RETIRED from the live path
 * (dated note in that class; it survives for the geometry gates and the
 * gallery-era record — the task allows keeping it when the gates need
 * it, and fifteen committed rungs compile its pure math).
 */
public class QrScanActivity extends AppCompatActivity {

    public static final String EXTRA_TEXT = "qr_text";
    private static final int REQ_PERM = 201;
    private static final int REQ_GALLERY = 300;

    // v1.4.37 — the decode throttle: ~5 decode passes/s. The fps comes
    // from the CAMERA (counted separately); the decoder only needs a
    // steady aim, not every frame.
    private static final long DECODE_INTERVAL_MS = 200;
    // the fps ticker period (the qr fps= diag line)

    // v1.4.37-beta4 (P10) — the scanner session's fps counters (the
    // browser's session summary reads them; 0 = the scanner never ran)
    public static volatile int cFpsMin = 0;
    public static volatile long cFpsSum = 0;
    public static volatile int cFpsN = 0;

    public static String cFpsAvg() {
        return cFpsN > 0 ? String.valueOf(cFpsSum / cFpsN) : "0";
    }
    private static final long FPS_PERIOD_MS = 2000;

    private PreviewView pvPreview;
    private TextView tvHint;
    private TextView rotBadge;
    private ImageButton btnTorch;
    private View scanLine;
    private LinearLayout topBar, bottomBar;
    private android.animation.ValueAnimator scanAnim;

    private ProcessCameraProvider provider;
    private Preview preview;
    private ImageAnalysis analysis;
    private Camera camera;

    // v1.4.36 — the session-only escape-hatch offset (the rotate button's
    // +90 taps). Under CameraX it re-targets the use cases' rotation —
    // IN MEMORY ONLY, dies with the session, never persisted (P4: the
    // persisted corrections are gone; held vertical is upright with zero
    // taps by construction).
    private int userOffset = 0;

    private boolean torchOn, cameraFailed, denied, done, flashAvailable;
    private boolean cameraStarted = false;

    // ------------------------------------------------------------ P2c/P3
    // THE DECOUPLE: one single-thread executor owns the analysis callback
    // (copy + close, ~5 ms), another owns the decode. Neither is the
    // camera thread — CameraX drives capture on its own; nothing the
    // decoder does can hold a frame open or stall the pipeline.
    private ExecutorService analysisExec;
    private ExecutorService decodeExec;
    // the one-snapshot guard: while a copied snapshot is owned by the
    // decode, the callback drops frames (fps keeps counting) — the reused
    // buffers are never overwritten mid-decode (no per-frame allocation,
    // no torn frames; the CameraX shape of the old maxImages cap).
    private final AtomicBoolean snapshotInFlight = new AtomicBoolean(false);

    // the reused frame buffers (the plane-reuse law, v1.3.89: no per-frame
    // allocation on the callback path)
    private static byte[] yBuf = null, uBuf = null, vBuf = null;

    // the fps accounting: every delivered frame counts; the ticker logs
    // "qr fps=N" every FPS_PERIOD_MS (the P1/P3 acceptance metric).
    private long fpsWindowStart = 0;
    private int fpsFrames = 0;
    private int lastFps = 0;

    // v1.4.37 — the leg-memory verification (P2d): the diag carries the
    // ride count — how many frames the session memory opened (winner= on
    // consecutive frames, the memory law's proof) and the last winner.
    private int memRides = 0;
    private int lastWinnerSeen = -1;
    private long missLogAt = 0;
    private long lastDecodeAt = 0;

    // ------------------------------------------------------------ UI

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        Fx.theme(this);          // status-bar / nav-bar colors follow the skin
        // v1.4.37 — THE DATED MIGRATION (2026-12-01, P4): the persisted
        // MEASURED rotation corrections are DEAD. The v1.4.36 marker
        // leg's per-(model, sensor) quarter-turn keys never measured on
        // the field device — the stripe capture they depend on dies on
        // this HAL — and a key that exists only sometimes cannot steer
        // the scene. Every matching key is DELETED on this open; no code
        // path reads or writes them after this date (see Prefs).
        try { com.bolt.browser.util.Prefs.get(this).migrateQrRotV1437(); }
        catch (Throwable ignored) {}
        // the v1.4.35 migration rides beside it (a device upgrading from
        // <= v1.4.34 still carries the dead qrUserOffset.*/qrRotOffset.*
        // keys — they die here too, dated 2026-11-30)
        try { com.bolt.browser.util.Prefs.get(this).migrateQrOffsetsV1435(); }
        catch (Throwable ignored) {}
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

        // THE PROVEN ENGINE'S PREVIEW SURFACE: PreviewView owns the
        // buffer-to-display transform (HAL quirks, producer transforms,
        // re-derivation on config change — CameraX's whole job). FIT_CENTER
        // is the v1.4.34 letterbox law by construction: the full upright
        // 4:3 scene, aspect-true, uniform black bars on the overflow axis,
        // nothing cropped, nothing zoomed (min-fit, never cover).
        pvPreview = new PreviewView(this);
        pvPreview.setScaleType(PreviewView.ScaleType.FIT_CENTER);
        root.addView(pvPreview, new FrameLayout.LayoutParams(-1, -1));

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
     *  between a generous target and leaving mask room to aim.
     *  v1.4.37 — the hole is ALSO the decode crop's anchor (P2a): the
     *  viewfinder rect (+15% margin) is the only region the legs run
     *  morphology on. */
    private void addViewfinder(FrameLayout root) {
        android.util.DisplayMetrics dm = getResources().getDisplayMetrics();
        int shortEdge = Math.min(dm.widthPixels, dm.heightPixels);
        int hole = Math.min(Fx.dp(this, 340), (int) (shortEdge * 0.78f));
        vfHole = hole;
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

    private int vfHole = 0;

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

        // v1.4.37 — THE ESCAPE-HATCH PILL: the session-only offset when
        // the user's taps shifted the target rotation (visible when
        // non-zero; dies with the session — nothing persists).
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
        // v1.4.37 — THE SESSION-ONLY ESCAPE HATCH: CameraX owns the
        // transform, so a quarter-turn of the use cases' TARGET ROTATION
        // is the one honest correction left — the preview transform and
        // the per-frame rotationDegrees re-derive from it together. Tap
        // shifts +90°, long-press resets; IN MEMORY ONLY (the persisted
        // qrMeasRot.* corrections were deleted with the migration — P4).
        rot.setOnClickListener(v -> {
            userOffset = (userOffset + 90) % 360;
            Fx.toast(this, userOffset == 0
                    ? "Preview offset +90° (back to 0)"
                    : "Preview offset +" + userOffset + "° — long-press to reset");
            renderRotBadge();
            applyTargetRotation();
        });
        rot.setOnLongClickListener(v -> {
            if (userOffset == 0) return false;
            userOffset = 0;
            Fx.toast(this, "Preview offset reset");
            renderRotBadge();
            applyTargetRotation();
            return true;
        });
        topBar.addView(rot, new LinearLayout.LayoutParams(-2, -2));
    }

    /** the offset pill: visible only while the SESSION-ONLY offset is
     *  non-zero (nothing persists — the pill dies with the session
     *  together with the offset it names). */
    private void renderRotBadge() {
        if (rotBadge == null) return;
        if (userOffset == 0) {
            rotBadge.setVisibility(View.GONE);
        } else {
            rotBadge.setVisibility(View.VISIBLE);
            rotBadge.setText("+" + userOffset + "°");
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
            applyTorch();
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
        startExecs();
        // v1.4.37 — a fresh SESSION for the decode leg memory too: the last
        // session's winning leg never rides the next open's first frame.
        QrCore.resetLiveLegMemory();
        memRides = 0;
        lastWinnerSeen = -1;
        startCamera();
    }

    @Override
    protected void onPause() {
        unbindCamera();
        stopExecs();
        super.onPause();
    }

    @Override
    protected void onDestroy() {
        if (scanAnim != null) try { scanAnim.cancel(); } catch (Throwable ignored) {}
        unbindCamera();
        stopExecs();
        super.onDestroy();
    }

    private void startExecs() {
        if (analysisExec == null) analysisExec = Executors.newSingleThreadExecutor(r -> {
            android.os.Process.setThreadPriority(android.os.Process.THREAD_PRIORITY_BACKGROUND);
            return new Thread(r, "bolt-qr-cb");
        });
        if (decodeExec == null) decodeExec = Executors.newSingleThreadExecutor(r -> {
            android.os.Process.setThreadPriority(android.os.Process.THREAD_PRIORITY_BACKGROUND);
            return new Thread(r, "bolt-qr-decode");
        });
    }

    private void stopExecs() {
        if (analysisExec != null) { analysisExec.shutdownNow(); analysisExec = null; }
        if (decodeExec != null) { decodeExec.shutdownNow(); decodeExec = null; }
        snapshotInFlight.set(false);
        fpsFrames = 0;
        fpsWindowStart = 0;
    }

    @Override
    public void onRequestPermissionsResult(int code, String[] perms, int[] results) {
        super.onRequestPermissionsResult(code, perms, results);
        if (code != REQ_PERM) return;
        if (results.length > 0 && results[0] == PackageManager.PERMISSION_GRANTED) {
            denied = false;
            startCamera();
        } else {
            denied = true;
            tvHint.setText(R.string.qr_camera_denied);
        }
    }

    // ------------------------------------------------------------ camera
    // v1.4.37 — THE PROVEN ENGINE. No producer probe, no stripe
    // calibration, no marker leg, no qrMeasRot.*, no undo modes, no
    // base-angle table, no hand-built matrix: CameraX binds Preview +
    // ImageAnalysis and answers every question the old stack guessed at.

    private void startCamera() {
        if (done || denied || cameraFailed || cameraStarted) return;
        if (ContextCompat.checkSelfPermission(this, Manifest.permission.CAMERA)
                != PackageManager.PERMISSION_GRANTED) return;
        try {
            ListenableFuture<ProcessCameraProvider> fut =
                    ProcessCameraProvider.getInstance(this);
            fut.addListener(() -> {
                try {
                    provider = fut.get();
                    bindUseCases();
                } catch (Throwable t) {
                    cameraFailure();
                }
            }, ContextCompat.getMainExecutor(this));
        } catch (Throwable t) {
            cameraFailure();
        }
    }

    private void bindUseCases() {
        if (provider == null || decodeExec == null || analysisExec == null) return;
        try {
            // THE 4:3 STREAM LAW (v1.4.34, kept): both use cases prefer the
            // aspect-4:3 resolution under the 1920 cap — the decode plane
            // carries ~33% more vertical scene than the 16:9 pick, and the
            // preview and the decode plane frame the scene identically
            // (FIT_CENTER shows exactly what the decoder sees).
            ResolutionSelector rs = new ResolutionSelector.Builder()
                    .setAspectRatioStrategy(new AspectRatioStrategy(
                            androidx.camera.core.AspectRatio.RATIO_4_3,
                            AspectRatioStrategy.FALLBACK_RULE_AUTO))
                    .setResolutionStrategy(new ResolutionStrategy(
                            new android.util.Size(1600, 1200),
                            ResolutionStrategy.FALLBACK_RULE_CLOSEST_HIGHER_THEN_LOWER))
                    .build();

            preview = new Preview.Builder().setResolutionSelector(rs).build();
            preview.setSurfaceProvider(pvPreview.getSurfaceProvider());

            analysis = new ImageAnalysis.Builder()
                    .setResolutionSelector(rs)
                    .setBackpressureStrategy(ImageAnalysis.STRATEGY_KEEP_ONLY_LATEST)
                    .setOutputImageFormat(ImageAnalysis.OUTPUT_IMAGE_FORMAT_YUV_420_888)
                    .build();
            analysis.setAnalyzer(analysisExec, this::onFrame);

            CameraSelector selector = new CameraSelector.Builder()
                    .requireLensFacing(CameraSelector.LENS_FACING_BACK).build();
            provider.unbindAll();
            camera = provider.bindToLifecycle(this, selector, preview, analysis);
            cameraStarted = true;
            applyTorch();
            applyTargetRotation();
            flashAvailable = camera.getCameraInfo().hasFlashUnit();
            btnTorch.setVisibility(flashAvailable ? View.VISIBLE : View.GONE);
            try {
                Diag.log(this, "qr open model=" + android.os.Build.MODEL
                        + " engine=camerax"
                        + " rotDeg=per-frame"
                        + " offset=" + userOffset);
            } catch (Throwable ignored) {}
        } catch (Throwable t) {
            cameraFailure();
        }
    }

    /** the escape hatch + the initial target rotation: the activity is
     *  portrait-locked (ROTATION_0 forever); the session-only offset rides
     *  on top. Both use cases re-derive their transforms from this — the
     *  preview and the decode plane stay in lockstep. */
    private void applyTargetRotation() {
        try {
            int rot = ((userOffset % 360) + 360) % 360;
            switch (rot) {
                case 90: rot = Surface.ROTATION_90; break;
                case 180: rot = Surface.ROTATION_180; break;
                case 270: rot = Surface.ROTATION_270; break;
                default: rot = Surface.ROTATION_0; break;
            }
            if (preview != null) preview.setTargetRotation(rot);
            if (analysis != null) analysis.setTargetRotation(rot);
        } catch (Throwable ignored) {}
    }

    private void applyTorch() {
        try {
            if (camera == null) return;
            CameraControl ctrl = camera.getCameraControl();
            ctrl.enableTorch(torchOn);
        } catch (Throwable ignored) {}
    }

    private void unbindCamera() {
        try {
            if (analysis != null) analysis.clearAnalyzer();
        } catch (Throwable ignored) {}
        try {
            if (provider != null) provider.unbindAll();
        } catch (Throwable ignored) {}
        preview = null;
        analysis = null;
        camera = null;
        provider = null;
        cameraStarted = false;
    }

    private void cameraFailure() {
        cameraFailed = true;
        unbindCamera();
        runOnUiThread(() -> tvHint.setText(R.string.qr_camera_failed));
    }

    // ------------------------------------------------------------ P2a/c
    // THE FRAME PATH: copy → close → decode. The callback never decodes;
    // the decoder never touches a live Image.

    private void onFrame(ImageProxy im) {
        try {
            // the fps counter counts EVERY delivered frame (the P1/P3
            // acceptance metric — the preview's smoothness, not the decode
            // cadence)
            fpsFrames++;
            if (fpsWindowStart == 0) fpsWindowStart = SystemClock.uptimeMillis();
            long now = SystemClock.uptimeMillis();
            if (now - fpsWindowStart >= FPS_PERIOD_MS) {
                lastFps = (int) (fpsFrames * 1000L / Math.max(1, now - fpsWindowStart));
                fpsWindowStart = now;
                fpsFrames = 0;
                // v1.4.37-beta4 (P10) — the session counters (min + avg)
                if (cFpsN == 0 || (lastFps > 0 && lastFps < cFpsMin) || cFpsMin == 0) {
                    if (lastFps > 0) cFpsMin = lastFps;
                }
                cFpsSum += lastFps;
                cFpsN++;
                try {
                    Diag.log(this, "qr fps=" + lastFps + " decodeMs="
                            + lastDecodeMs + " memRides=" + memRides);
                } catch (Throwable ignored) {}
            }
            if (done || im == null) { if (im != null) im.close(); return; }
            // the decode throttle: ~5 passes/s (the decoder needs a steady
            // aim, not every frame — the camera keeps streaming at full
            // rate either way)
            if (now - lastDecodeAt < DECODE_INTERVAL_MS) { im.close(); return; }
            // the one-snapshot guard: a decode in flight owns the reused
            // buffers — drop this frame instead of tearing the previous
            // one (KEEP_ONLY_LATEST semantics by hand; no frame queue can
            // back up, the CameraX shape of the old maxImages cap)
            if (!snapshotInFlight.compareAndSet(false, true)) { im.close(); return; }
            lastDecodeAt = now;
            int w = 0, h = 0, rotDeg = 0;
            byte[] y = null, u = null, v = null;
            try {
                w = im.getWidth();
                h = im.getHeight();
                try { rotDeg = im.getImageInfo().getRotationDegrees(); }
                catch (Throwable ignored) {}
                y = yPlane(im);
                u = uvPlane(im, 1, uBuf);
                v = uvPlane(im, 2, vBuf);
                uBuf = u;
                vBuf = v;
            } finally {
                // IMMEDIATELY — the Image lifetime ends here; the decode
                // below runs on buffers that belong to us
                im.close();
            }
            if (y == null || w <= 0 || h <= 0) {
                snapshotInFlight.set(false);
                return;
            }
            final int fw = w, fh = h, frot = rotDeg;
            final byte[] fy = y, fu = u, fv = v;
            decodeExec.execute(() -> {
                try {
                    decodeSnapshot(fy, fu, fv, fw, fh, frot);
                } finally {
                    snapshotInFlight.set(false);
                }
            });
        } catch (Throwable t) {
            try { im.close(); } catch (Throwable ignored) {}
            snapshotInFlight.set(false);
        }
    }

    /** v1.4.37 — THE DECODE (on the dedicated executor): crop the
     *  viewfinder region (+15% margin) out of the upright plane, run the
     *  UNCHANGED QrCore leg kit on the crop, report. */
    private void decodeSnapshot(byte[] y, byte[] u, byte[] v, int w, int h, int rotDeg) {
        long t0 = SystemClock.uptimeMillis();
        try {
            // THE UPRIGHT PLANE: rotationDegrees (CameraX, truthful per
            // frame) is the only orientation input — P4's zero-tap law.
            int rot = ((rotDeg % 360) + 360) % 360;
            int upW = (rot == 90 || rot == 270) ? h : w;
            int upH = (rot == 90 || rot == 270) ? w : h;
            // THE VIEWFINDER CROP (+15% margin, P2a): the hole maps to the
            // CENTER of the upright frame (the FIT_CENTER content is
            // centered and the hole is centered); its scene size is the
            // hole / the content scale. The content scale rides the
            // min-fit letterbox: s = min(viewW/upW, viewH/upH) — recoverable
            // from the view dims without touching the display pipeline.
            int[] rect = viewfinderRect(upW, upH);
            if (rect == null) return;
            QrCore.Plane crop = QrCore.rotateCropY(y, w, h, rot,
                    rect[0], rect[1], rect[2], rect[3]);
            if (crop == null || crop.w < 64 || crop.h < 64) return;
            // the chroma crop rides LAZILY (the U/V legs rotate-crop their
            // chroma from the already-snapshotted full planes on first
            // touch — the plain frames that exit on leg one never pay it;
            // the half-res green leg halves the crop INSIDE QrCore)
            int cw = (crop.w + 1) / 2, ch = (crop.h + 1) / 2;
            QrCore.UvSource src = new QrCore.UvSource() {
                private byte[] cu = null, cv = null;
                private boolean done2 = false;
                @Override public byte[] u() { ensure(); return cu; }
                @Override public byte[] v() { ensure(); return cv; }
                @Override public int cw() { return cw; }
                @Override public int ch() { return ch; }
                private void ensure() {
                    if (done2) return;
                    done2 = true;
                    try {
                        if (u != null && v != null) {
                            int fcw = (w + 1) / 2, fch = (h + 1) / 2;
                            QrCore.Plane pu = QrCore.rotateCropY(u, fcw, fch, rot,
                                    rect[0] / 2, rect[1] / 2,
                                    rect[2] / 2, rect[3] / 2);
                            QrCore.Plane pv2 = QrCore.rotateCropY(v, fcw, fch, rot,
                                    rect[0] / 2, rect[1] / 2,
                                    rect[2] / 2, rect[3] / 2);
                            if (pu != null) cu = pu.data;
                            if (pv2 != null) cv = pv2.data;
                        }
                    } catch (Throwable ignored) {}
                }
            };
            // THE SESSION MEMORY RIDE (P2d's proof): the plan's first leg
            // IS the last winner — the diag counts the ride when the plan
            // actually opened with it (a memory leg that misses still rode
            // first; the count reads the EXECUTED plan after the call).
            int prevWinner = QrCore.lastWinningLeg;
            String text = QrCore.decodeLiveFrame(crop.data, crop.w, crop.h, src);
            lastDecodeMs = (int) (SystemClock.uptimeMillis() - t0);
            boolean win = text != null && !text.trim().isEmpty();
            if (prevWinner > 0 && QrCore.lastPlan != null
                    && QrCore.lastPlan.length > 0
                    && QrCore.lastPlan[0] == prevWinner) {
                memRides++;
            }
            // the crop's Y is the plane the legs ran on — the stats read it
            // (passed straight through; no cross-thread field)
            if (win || SystemClock.uptimeMillis() - missLogAt > 2000) {
                logLegs(win);
                logGreenStats(src, crop.data, crop.w, crop.h, win);
                if (!win) missLogAt = SystemClock.uptimeMillis();
            }
            if (win) {
                lastWinnerSeen = QrCore.lastWinningLeg;
                deliver(text.trim());
            }
        } catch (Throwable ignored) {
        }
    }

    private int lastDecodeMs = 0;

    /** the viewfinder rect in upright-scene coords (+15% margin each side,
     *  clamped): the viewfinder hole is the view's centered square; the
     *  FIT_CENTER content is the scene's centered min-fit — so the hole
     *  maps to the scene's centered rectangle whose size is hole/s where
     *  s = min(viewW/upW, viewH/upH) (the view dims come from the preview
     *  view; a not-yet-laid-out view degenerates to the FULL scene — the
     *  crop widens to the whole frame rather than guessing). */
    private int[] viewfinderRect(int upW, int upH) {
        try {
            int vw = pvPreview != null ? pvPreview.getWidth() : 0;
            int vh = pvPreview != null ? pvPreview.getHeight() : 0;
            float s = 1f;
            if (vw > 0 && vh > 0 && upW > 0 && upH > 0) {
                s = Math.min(vw / (float) upW, vh / (float) upH);
            }
            int hole = vfHole > 0 ? vfHole : Math.min(upW, upH);
            int hw = Math.min(upW, Math.max(64, Math.round(hole / s)));
            int hh = Math.min(upH, Math.max(64, Math.round(hole / s)));
            int l = (upW - hw) / 2, t = (upH - hh) / 2;
            int r = l + hw, b = t + hh;
            // +15% margin per side (P2a) — the aim wobble and the hole's
            // bracket inset both live inside it
            int mx = Math.round(hw * 0.15f), my = Math.round(hh * 0.15f);
            l = Math.max(0, l - mx); t = Math.max(0, t - my);
            r = Math.min(upW, r + mx); b = Math.min(upH, b + my);
            return new int[]{l, t, r, b};
        } catch (Throwable t) {
            return null;
        }
    }

    /** v1.4.37 — the per-leg ms diag (the v1.4.36 line, extended): the
     *  executed plan + per-leg ms + the winner + the MEMORY RIDE (the
     *  P2d consecutive-frame proof: mem=rides on the next frame's plan
     *  opening with the session memory). */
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
                    + " ms=" + m + " total=" + total
                    + " mem=" + (memRides > 0 ? "ride" : "none")
                    + " rides=" + memRides
                    // v1.4.37-beta4 (P8) — the budget rows: the frame's
                    // spent decode time, the walk-cadence skips + why
                    + " budget=" + QrCore.lastBudgetUsedMs
                    + " skip=" + QrCore.lastSkipCount
                    + (QrCore.lastSkipReason.isEmpty() ? ""
                            : " skipWhy=" + QrCore.lastSkipReason)
                    + " streak=" + QrCore.missStreakOut;
            if (win) Diag.log(this, line);
            else if (SystemClock.uptimeMillis() - missLogAt > 2000) {
                Diag.log(this, line);
            }
        } catch (Throwable ignored) {}
    }

    /** v1.4.37 — THE GREENNESS STATS DIAG (P2d): the live plane's numbers,
     *  so the next field report tunes the floor WITHOUT guessing —
     *  max (the greenness plane's peak), p99out (the 99th percentile of
     *  the pixels OUTSIDE the dot band — the glare/exposure ceiling the
     *  floor must clear), band (the dot-band pixel count at the current
     *  floor). Computed on the CROP (the same plane the legs ran) on the
     *  win + every 2 s of misses. */
    private void logGreenStats(QrCore.UvSource src, byte[] ys, int w, int h,
            boolean win) {
        try {
            byte[] u = src.u(), v = src.v();
            if (u == null || v == null) return;
            byte[] g = QrCore.greennessOfUv(u, v, ys, w, h,
                    src.cw(), src.ch());
            if (g == null) return;
            long[] st = QrCore.greenStats(g, w, h);
            Diag.log(this, "qr green stats max=" + st[0] + " p99out=" + st[1]
                    + " band=" + st[2] + " floor=" + st[3]
                    + " plane=" + w + "x" + h
                    + (win ? " (winning leg)" : ""));
        } catch (Throwable ignored) {}
    }

    // ------------------------------------------------------------ YUV

    /** the Y plane de-strided into a tight w*h buffer (rowStride can exceed
     *  width; some devices also use pixelStride > 1 — handled). The buffer
     *  is REUSED across frames (v1.3.89: at 1600x1200 the old per-frame
     *  allocation was ~2 MB x frames of pure GC churn). Runs on the
     *  analysis callback thread — the Image is read and closed HERE, the
     *  decode never touches it. */
    private byte[] yPlane(ImageProxy im) {
        try {
            ImageProxy.PlaneProxy p = im.getPlanes()[0];
            java.nio.ByteBuffer buf = p.getBuffer();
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
        } catch (Throwable t) {
            return null;
        }
    }

    /** one chroma plane de-strided into a tight w*h buffer (the U/V
     *  snapshots — taken in the callback BEFORE the Image closes, the
     *  decode-side laziness is the crop-level laziness below). */
    private byte[] uvPlane(ImageProxy im, int which, byte[] reuse) {
        try {
            ImageProxy.PlaneProxy p = im.getPlanes()[which];
            java.nio.ByteBuffer buf = p.getBuffer();
            int w = (im.getWidth() + 1) / 2, h = (im.getHeight() + 1) / 2;
            int rs = p.getRowStride(), ps = p.getPixelStride();
            byte[] out;
            if (reuse != null && reuse.length >= w * h) out = reuse;
            else out = new byte[w * h];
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
        } catch (Throwable t) {
            return null;
        }
    }

    private void deliver(String text) {
        runOnUiThread(() -> {
            if (done || isFinishing()) return;
            done = true;
            try {
                pvPreview.performHapticFeedback(HapticFeedbackConstants.VIRTUAL_KEY);
            } catch (Throwable ignored) {}
            Intent out = new Intent();
            out.putExtra(EXTRA_TEXT, text);
            setResult(RESULT_OK, out);
            finish();
        });
    }

    // ------------------------------------------------------------ gallery fallback

    private void pickFromGallery() {
        // v1.4.37-beta2 (P1) — the gallery session leg memory resets per
        // scanner session (exactly like the live path's per-openCamera
        // reset): the winner of one pick rides FIRST on the next pick's
        // first rung.
        com.bolt.browser.util.QrCore.resetGalleryLegMemory();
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
            // v1.4.37-beta2 (P1) — THE GALLERY DIAG (the live plan's field
            // channel): the executed plan + winner + total ms + the winning
            // rung's scale + whether the session memory rode. Base-domain
            // free — the decoded TEXT never rides a diag line (the
            // NO-SECRET-DIAG law).
            try {
                int[] plan = com.bolt.browser.util.QrCore.lastGalleryPlan;
                long[] legMs = com.bolt.browser.util.QrCore.lastGalleryLegMs;
                StringBuilder sb = new StringBuilder("qr gallery plan=");
                for (int i = 0; i < plan.length; i++) {
                    if (i > 0) sb.append(",");
                    sb.append(com.bolt.browser.util.QrCore.glegName(plan[i]));
                    if (i < legMs.length) sb.append(":").append(legMs[i]);
                }
                sb.append(" winner=")
                        .append(com.bolt.browser.util.QrCore.lastGalleryWinningLeg >= 0
                                ? com.bolt.browser.util.QrCore.glegName(
                                        com.bolt.browser.util.QrCore.lastGalleryWinningLeg)
                                : "none")
                        .append(" ms=").append(Qr.lastGalleryMs)
                        .append(" scale=").append(Qr.lastGalleryScale)
                        .append(" mem=").append(Qr.lastGalleryMemRode ? "rides" : "fresh");
                com.bolt.browser.util.Diag.log(this, sb.toString());
            } catch (Throwable ignored) {}
            runOnUiThread(() -> {
                if (text != null && !text.trim().isEmpty()) deliver(text.trim());
                else Fx.toast(this, getString(R.string.qr_not_found));
            });
        }, "bolt-qr-gallery").start();
    }
}
