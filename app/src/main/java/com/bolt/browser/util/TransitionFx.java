package com.bolt.browser.util;

import android.animation.ValueAnimator;
import android.app.Dialog;
import android.content.Context;
import android.graphics.Bitmap;
import android.graphics.Canvas;
import android.graphics.Paint;
import android.graphics.Rect;
import android.view.View;
import android.view.ViewGroup;

import java.util.ArrayList;
import java.util.List;
import com.bolt.browser.R;

import java.util.Random;

/**
 * v1.4.37-beta19 (P1) — THE TRANSITION FAMILY (the maintainer's ask: "the
 * closing animations using the thanos snap disappear kind of animation
 * would be cool when closing menus and all, also while scrolling the
 * toolbars disintegrate animation, make it just as a testing feature I
 * need to test first in the next beta before confirming. Also in
 * appearance give the ability to choose from the different transitions
 * like the thanos snap disintegrate, default sliding ones, fade etc.").
 *
 * ONE preference (`uiTransition`) owns HOW every sheet/menu closes and how
 * the scroll-hidden toolbars leave — three styles:
 *
 *  - **Slide** (0, the default): today's exact behavior (the spring slide
 *    + the bar slides). Nothing moves for anyone who never opens the row.
 *  - **Fade** (1): the sheet's pixels stay put and simply fade away —
 *    the calm option.
 *  - **Snap** (2, the TESTING tier): the Thanos-snap disintegration — the
 *    view is rasterized once, fully-transparent samples are skipped, and
 *    every opaque sample becomes a particle. v1.4.37-beta21 (P3) — THE
 *    WIPE LAW: a wipe front sweeps LEFT-TO-RIGHT across the target. 
 *    v1.4.37-beta22 (P2b) — THE BITMAP-SLICE LAW: the front is not sparse
 *    dots — the captured BITMAP itself stays whole right of the front
 *    and the dust flies off it, so the panel reads as a true wipe at
 *    every instant (and the bar area behind the front is never
 *    see-through: the white-strip-through-the-dust corpse).
 *
 * v1.4.37-beta22 (P2a) — THE HOST LAW (the white-rectangle + floating-
 * buttons corpse): the overlay used to ride the TARGET'S OWN PARENT.
 * The chrome bars' parent is the weighted vertical LinearLayout (the
 * floating chrome column: top_group, a weight-1 Space, dl_shelf,
 * bottombar) — a positioned child (fixed height + the bottom bar's own
 * top as topMargin) appended to it overflowed the column, the weighted
 * Space collapsed to ZERO, and the REAL bars were re-laid at the TOP of
 * the screen where their "+own height" away-translations no longer
 * moved them off-screen: the bottom bar's opaque background painted a
 * white rectangle over the page and its buttons floated near the top —
 * exactly the field report. THE LAW: the overlay NEVER enters a parent
 * whose measurement it can disturb — it rides the NEAREST FrameLayout
 * ANCESTOR (flRoot for the bars, the decor for dialogs; a FrameLayout's
 * children are absolutely positioned by margins and a new child never
 * re-flows its siblings), placed at the target's accumulated
 * left/top + translation chain — so the dust lives exactly where the
 * target is, in any nesting, and no sibling ever moves because of it.
 *
 * THE BOUNDS (the perf law): particles are capped (sheets 720, bars 300
 * each), sampled on a coarse grid (~4–10 px cell) from a single capture;
 * the overlay is ONE added View that invalidates itself per frame via one
 * ValueAnimator; the whole effect lives ≤ 700 ms and removes its view
 * from the hierarchy afterwards. The Motion tier stays sovereign
 * (`Motion.enabled` false or the Off tier = instant close, no animator,
 * no capture).
 */
public final class TransitionFx {

    /** the pref key (Prefs.uiTransition reads/writes it). */
    public static final String PREF = "uiTransition";

    /** the styles (the stored ints — never renumber). */
    public static final int SLIDE = 0;
    public static final int FADE = 1;
    public static final int SNAP = 2;

    /** v1.4.37-beta20 (P2) — THE FINER-DUST CAPS (twice the samples of the
     *  beta19 round; each grain rides ~half the cell — the maintainer's
     *  "make the disintegrated particles smaller").
     *  v1.4.37-beta36 (P7) — THE PARTICLE DIET (the field: "this beta
     *  feels a lot more sluggish and slower in switching menus"): the
     *  caps climbed to 1440/560 and the field log read `snap sheet
     *  parts=1510` — 1510 drawCircle calls per animator FRAME for 700 ms
     *  (~63 K circles per close, twice per fling for the bars) on a
     *  low-end GPU. THE LAW: sheets 480, bars 200 (the dust reads the same
     *  at 60 fps — the eye cannot track >400 moving grains), the sheet
     *  storm shortens 700 -> 500 ms, and the SCROLL-hide bar dust retired
     *  entirely this round (BrowserActivity.hideSlideRun — the lingering
     *  artifacts + the armed/skip churn). */
    private static final int SHEET_CAP = 480;
    private static final int BAR_CAP = 200;

    private TransitionFx() {}

    /** the stored style (default Slide — the shipped look is untouched). */
    public static int style(Context c) {
        try {
            return Prefs.get(c).i(PREF, SLIDE);
        } catch (Throwable t) {
            return SLIDE;
        }
    }

    /** the style's label (the Appearance row + the choice sheet). */
    public static String label(Context c, int s) {
        switch (s) {
            case FADE: return "Fade";
            case SNAP: return "Snap disintegrate";
            default: return "Slide";
        }
    }

    /** true when the stored style is the snap tier. */
    public static boolean isSnap(Context c) { return style(c) == SNAP; }

    /** the full choice list (in stored-int order 0..2). */
    public static String[] labels() {
        return new String[]{ "Slide", "Fade", "Snap disintegrate" };
    }

    // ------------------------------------------------------------- the doors

    /**
     * THE UNIVERSAL SHEET CLOSE (the router every menu close can call):
     * Slide rides the existing spring exit, Fade fades the decorView out,
     * Snap disintegrates it. The Motion Off tier dismisses instantly.
     */
    public static void dismissSheet(Dialog d) {
        try {
            if (d == null || !d.isShowing()) return;
            View decor = d.getWindow() != null ? d.getWindow().getDecorView() : null;
            if (decor == null) { d.dismiss(); return; }
            int s = style(decor.getContext());
            if (s == SLIDE || !Motion.enabled(decor.getContext())) {
                Ui.springDismissSheet(d);
                return;
            }
            if (s == SNAP) { snapDismiss(d, decor); return; }
            long ms = Motion.ms(decor.getContext(), 240L);
            if (ms <= 0L) { d.dismiss(); return; }
            decor.animate().alpha(0f).setDuration(ms)
                    .withEndAction(() -> {
                        try { d.dismiss(); } catch (Throwable ignored) {}
                    }).start();
        } catch (Throwable t) {
            try { d.dismiss(); } catch (Throwable ignored) {}
        }
    }

    /**
     * THE DRAGGED CLOSE (from SwipeDismissLayout): the sheet is mid-drag
     * at [content]'s current translation — the snap overlay is laid out
     * over the content WITH its translation, so the disintegration starts
     * exactly where the finger left the sheet. The Slide tier keeps the
     * door's exact historic exit (the rest-of-the-way slide of the sheet
     * itself, not the decor fade).
     */
    public static void dismissDragged(Dialog d, View content) {
        try {
            if (d == null) return;
            int s = style(content.getContext());
            if (s == SLIDE || !Motion.enabled(content.getContext())) {
                long ms = Motion.ms(content.getContext(), 200L);
                if (ms <= 0L) { d.dismiss(); return; }
                content.animate().cancel();
                content.animate()
                        .translationY(content.getHeight() * 1.05f)
                        .setDuration(ms)
                        .setInterpolator(new android.view.animation
                                .AccelerateInterpolator(1.3f))
                        .withEndAction(() -> {
                            try { d.dismiss(); } catch (Throwable ignored) {}
                        }).start();
                return;
            }
            if (s == SNAP) { snapDismiss(d, content); return; }
            // FADE
            View decor = d.getWindow() != null ? d.getWindow().getDecorView() : null;
            long ms = Motion.ms(content.getContext(), 200L);
            if (decor != null && ms > 0L) {
                decor.animate().alpha(0f).setDuration(ms)
                        .withEndAction(() -> {
                            try { d.dismiss(); } catch (Throwable ignored) {}
                        }).start();
                return;
            }
            d.dismiss();
        } catch (Throwable t) {
            try { d.dismiss(); } catch (Throwable ignored) {}
        }
    }

    // ------------------------------------------------------------- the snap

    /** one sampled particle: a colored dot that drifts and fades. */
    private static final class Particle {
        float x0, y0;        // origin (target-local px)
        float vx, vy;        // velocity px/s (upward + sideways drift)
        float size;          // px
        int color;
        long delay;          // ms before this particle leaves (the stagger)
    }

    /**
     * THE SNAP: rasterize [target] once, cover it with a particle overlay
     * riding a FrameLayout host laid out exactly over its frame, hide the
     * real view the same frame the dust lands, run the disintegration,
     * then dismiss the dialog. [target] may be the sheet's content view
     * OR the dialog's decor: the HOST LAW walks to the nearest FrameLayout
     * ancestor either way (the decor IS one), and the offset walk places
     * the overlay over the deepest panel inside it.
     *
     * v1.4.37-beta20 (P2) — THE PANEL-ONLY LAW: the anchor is the DEEPEST
     * visible child chain (the actual panel — the SwipeDismissLayout's
     * child, or the first visible child of the content frame), never the
     * veil/dim layers (they never enter the raster again).
     */
    public static void snapDismiss(final Dialog d, View target) {
        try {
            View anchor = deepestPanel(target);
            Bitmap[] keep = new Bitmap[1];
            List<Particle> ps = sampleParticles(anchor, SHEET_CAP, 260f, keep);
            ViewGroup host = frameHost(anchor);
            if (host == null || ps == null || ps.isEmpty()) {
                // v1.4.37-beta28 (P6) — the honest skip line (the field's
                // "the thanos snap disintegrate effect might be not working
                // properly" report now names the dead leg in one look)
                try {
                    com.bolt.browser.util.Diag.log(anchor.getContext(),
                            "snap skip reason=empty cls="
                                    + anchor.getClass().getSimpleName());
                } catch (Throwable ignored) {}
                if (keep[0] != null) keep[0].recycle();
                d.dismiss(); return;
            }
            // v1.4.37-beta28 (P6) — one line per real run (the evidence
            // channel: a report with NO run line and NO skip line means
            // the door never reached the effect at all)
            try {
                com.bolt.browser.util.Diag.log(anchor.getContext(),
                        "snap sheet parts=" + ps.size()
                                + " cls=" + anchor.getClass().getSimpleName());
            } catch (Throwable ignored) {}
            runSnap(host, anchor, ps, 500L, () -> {
                try { d.dismiss(); } catch (Throwable ignored) {}
            }, keep[0]);
            anchor.setVisibility(View.INVISIBLE);
        } catch (Throwable t) {
            try { d.dismiss(); } catch (Throwable ignored) {}
        }
    }

    /**
     * THE PANEL SEEKER (the panel-only law's instrument): walk down from
     * [root] through single-visible-child containers until the view that
     * IS the visible panel (the sheet body) is found. A SwipeDismissLayout
     * or a content frame wrapping one sheet child resolves to that child.
     * Veil-ish children (the night veils, the dim layers — flat
     * semi-transparent full-bleed tints) are NEVER counted as the panel
     * and NEVER entered, so they can neither become the anchor nor ride
     * the raster's parent chain.
     */
    private static View deepestPanel(View root) {
        try {
            View v = root;
            for (int i = 0; i < 8 && v instanceof ViewGroup; i++) {
                ViewGroup g = (ViewGroup) v;
                View only = null;
                int vis = 0;
                for (int k = 0; k < g.getChildCount(); k++) {
                    View c = g.getChildAt(k);
                    if (c.getVisibility() != View.VISIBLE) continue;
                    if (isVeilish(c, g)) continue;   // tints never count
                    if (c.getWidth() <= 0 || c.getHeight() <= 0) continue;
                    vis++;
                    only = c;
                }
                if (vis != 1) break;
                if (only == null || only == v) break;
                v = only;
            }
            return v;
        } catch (Throwable t) {
            return root;
        }
    }

    /**
     * v1.4.37-beta20 (P2) — the veil test: a full-bleed, childless view
     * whose background is a FLAT semi-transparent ColorDrawable is a tint
     * layer (NightScreen's amber/black veils, dim overlays) — not content.
     * Those are exactly the layers whose pixels painted the "entire screen
     * disintegrates" corpse when they entered the raster.
     */
    private static boolean isVeilish(View v, ViewGroup parent) {
        try {
            if (v instanceof ViewGroup && ((ViewGroup) v).getChildCount() != 0) {
                return false;   // a container with children is content, not a tint
            }
            if (!(v.getBackground() instanceof android.graphics.drawable.ColorDrawable)) {
                return false;
            }
            android.graphics.drawable.ColorDrawable cd =
                    (android.graphics.drawable.ColorDrawable) v.getBackground();
            int a = (cd.getColor() >>> 24) & 0xFF;
            if (a >= 250) return false;    // fully opaque = a real surface
            return fullBleed(v, parent);
        } catch (Throwable t) {
            return false;
        }
    }

    /** does [v] span its parent's full area (the tint layer shape)? */
    private static boolean fullBleed(View v, ViewGroup parent) {
        try {
            return parent == null || (v.getLeft() <= 0 && v.getTop() <= 0
                    && v.getRight() >= parent.getWidth() - 1
                    && v.getBottom() >= parent.getHeight() - 1);
        } catch (Throwable t) {
            return false;
        }
    }

    /**
     * THE BARS SNAP (the scroll-hide arm of the ask): disintegrate the
     * top/bottom bar pixels as they hide. [gone] runs the actual hide
     * (the instant translation snap) the same frame the overlay lands,
     * so the pixels leave while the real views vanish beneath them. The
     * bars' own visibility is NOT touched — the caller's hide owns it
     * (showBarsNow must be able to bring them back untouched).
     */
    public static void snapBars(View topBar, View bottomBar, final Runnable gone) {
        try {
            long now = android.os.SystemClock.elapsedRealtime();
            // v1.4.37-beta20 (P2) — THE RE-ARM COOLDOWN (the field report:
            // the dust fired "many times" — every scroll bounce re-armed
            // the bar hide and each arm dusted again, one storm per fling
            // beat). One storm per cooldown window per bar pair; the hide
            // itself always runs.
            if (now - lastBarSnap < 650L) {
                // v1.4.37-beta28 (P6) — the cooldown skip is honest too
                // (one storm per window, the re-arm corpse's law)
                try {
                    com.bolt.browser.util.Diag.log(
                            topBar != null ? topBar.getContext()
                                    : (bottomBar != null ? bottomBar.getContext() : null),
                            "snap bars skip reason=cooldown");
                } catch (Throwable ignored) {}
                if (gone != null) gone.run();
                return;
            }
            if (topBar != null && topBar.getVisibility() == View.VISIBLE
                    && topBar.getWidth() > 0) {
                // v1.4.37-beta31 (P7) — THE BASE-SLICE RETIREMENT FOR BARS:
                // the beta30 kill (front 22 percent in, slice faded by 30
                // percent) still read a faint solid block under scroll jank
                // (the field: "disappears faster now but is still
                // noticeable"). A thin bar never needed the seam — the
                // particles alone carry the wipe. THE LAW: the bar dust
                // rides PARTICLES ONLY (base null: no bitmap, no slice, no
                // rectangle POSSIBLE — the storm is dots from frame one);
                // the panel/sheet wipe keeps its bitmap slice (the seam
                // matters there — the sparse-dots corpse lived on panels).
                List<Particle> ps = sampleParticles(topBar, BAR_CAP, 150f, null);
                ViewGroup host = frameHost(topBar);
                if (ps != null && !ps.isEmpty() && host != null) {
                    runSnap(host, topBar, ps, 420L, null, null);
                }
            }
            if (bottomBar != null && bottomBar.getVisibility() == View.VISIBLE
                    && bottomBar.getWidth() > 0) {
                List<Particle> ps = sampleParticles(bottomBar, BAR_CAP, 150f, null);
                ViewGroup host = frameHost(bottomBar);
                if (ps != null && !ps.isEmpty() && host != null) {
                    runSnap(host, bottomBar, ps, 420L, null, null);
                }
            }
            lastBarSnap = now;
            try {
                com.bolt.browser.util.Diag.log(
                        topBar != null ? topBar.getContext() : null,
                        "snap bars armed");
            } catch (Throwable ignored) {}
            if (gone != null) gone.run();
        } catch (Throwable t) {
            if (gone != null) gone.run();
        }
    }

    /** the bar-dust cooldown stamp (one storm per window). */
    private static volatile long lastBarSnap = 0L;

    /**
     * v1.4.37-beta22 (P2a) — THE HOST (the host law's instrument): the
     * NEAREST FrameLayout ANCESTOR of [v] — the only parent family a
     * margin-positioned overlay can never re-flow (a FrameLayout places
     * its children absolutely; adding one never re-measures its
     * siblings). The bars' own parent — the weighted vertical chrome
     * column — is walked PAST on purpose: an overlay riding it collapsed
     * the weight-1 Space and re-laid the real bars at the top of the
     * screen (the white-rectangle + floating-buttons corpse). Null when
     * no FrameLayout ancestor exists inside 12 hops (a plain dialog
     * content tree always carries one).
     */
    private static ViewGroup frameHost(View v) {
        try {
            View cur = v;
            for (int i = 0; i < 12 && cur != null; i++) {
                Object p = cur.getParent();
                if (!(p instanceof View)) return null;
                cur = (View) p;
                if (cur instanceof android.widget.FrameLayout) {
                    return (ViewGroup) cur;
                }
            }
            return null;
        } catch (Throwable t) {
            return null;
        }
    }

    /**
     * v1.4.37-beta22 (P2a) — the target's top-left corner in [host]'s
     * coordinate space: the accumulated left/top + translation chain
     * from the target up to (excluding) the host — a pure local walk,
     * immune to window gravity and platform matrix quirks. A mid-drag
     * sheet's dust starts exactly where the finger left it; a bar's dust
     * starts exactly over the bar.
     */
    private static int[] offsetIn(View target, View host) {
        int x = 0, y = 0;
        View v = target;
        while (v != null && v != host) {
            x += v.getLeft() + (int) v.getTranslationX();
            y += v.getTop() + (int) v.getTranslationY();
            Object p = v.getParent();
            v = p instanceof View ? (View) p : null;
        }
        return new int[]{x, y};
    }

    /** the target's parent as a ViewGroup (or null). */
    private static ViewGroup parentOf(View v) {
        try {
            return v.getParent() instanceof ViewGroup ? (ViewGroup) v.getParent() : null;
        } catch (Throwable t) {
            return null;
        }
    }

    /**
     * THE WIPE WAVE (v1.4.37-beta21 P3 — the wipe+disintegrate law): the
     * leave-time stagger is a wavefront along the X axis — a particle at
     * the left edge leaves at t=0, the right edge at t=span — so the
     * disintegration sweeps across the panel exactly like a wipe, and
     * the flight drift blows along the wipe (rightward wind + lift). The
     * wavefront is deterministic per-column (a clean wipe edge) with a
     * small jitter so the edge reads as dust, not a scanner bar.
     */
    /** THE SAMPLE PAIR (v1.4.37-beta22 P2b): the particles AND the
     *  captured bitmap — the wipe front's whole right side is the BITMAP
     *  itself (the bitmap-slice law), the dust flies off its left edge. */
    private static List<Particle> sampleParticles(View v, int cap, float spanMs,
                                                  Bitmap[] keep) {
        try {
            if (v.getWidth() <= 0 || v.getHeight() <= 0) return null;
            Bitmap bmp = Bitmap.createBitmap(v.getWidth(), v.getHeight(),
                    Bitmap.Config.ARGB_8888);
            Canvas c = new Canvas(bmp);
            v.draw(c);
            int w = bmp.getWidth(), h = bmp.getHeight();
            // the cell: aim near the cap for this view's area, floored at 6px
            // (the finer-dust law: twice the samples, half the grain)
            int cell = Math.max(6, (int) Math.round(
                    Math.sqrt((double) (w * h) / Math.max(1, cap))));
            List<Particle> out = new ArrayList<>();
            Random rnd = new Random(0x50DA42L);
            for (int y = cell / 2; y < h; y += cell) {
                for (int x = cell / 2; x < w; x += cell) {
                    int col = bmp.getPixel(x, Math.min(y, h - 1));
                    // the alpha floor: a dim scrim or veil at ~25% alpha is
                    // structure-less smear, never dustable content
                    if ((col >>> 24) < 96) continue;
                    Particle p = new Particle();
                    p.x0 = x;
                    p.y0 = y;
                    p.color = col;
                    p.size = cell * (0.30f + rnd.nextFloat() * 0.25f);
                    // the wipe wind: ALONG the sweep (rightward) with a
                    // gentle lift — dust blown off by the passing front,
                    // never the old all-at-once upward blast
                    p.vx = 70f + rnd.nextFloat() * 190f;
                    p.vy = -(15f + rnd.nextFloat() * 110f);
                    // THE WIPE FRONT: the leave-time rides the x position
                    // (left first, right last — the wipe edge), with a
                    // dust-level jitter so the front reads as sand
                    float xFrac = (float) x / (float) w;
                    p.delay = (long) (xFrac * spanMs + rnd.nextFloat() * 45f);
                    out.add(p);
                }
            }
            if (keep != null && keep.length > 0) {
                keep[0] = bmp;        // the slice base rides the overlay
            } else {
                bmp.recycle();
            }
            return out;
        } catch (Throwable t) {
            return null;
        }
    }

    /** the overlay: ONE view laid out exactly over [target] (same left,
     *  top, MEASURED size), ONE animator, removed at the end.
     *  v1.4.37-beta20 (P2) — THE MEASURED-GEOMETRY LAW: the overlay's
     *  LayoutParams are built ONLY from the target's measured
     *  getWidth()/getHeight() — the target's OWN LayoutParams (MATCH_PARENT
     *  forms) are NEVER propagated (the full-screen-overlay corpse of the
     *  panel-only law).
     *  v1.4.37-beta22 (P2a) — THE HOST LAW: [host] is a FRAMELAYOUT (the
     *  nearest ancestor); the overlay is placed by the target's
     *  accumulated offset chain in that host, so the chrome column's
     *  weighted measurement is never touched (the floating-bars corpse).
     *  (P2b) — THE BITMAP-SLICE LAW: the wipe front's still-whole right
     *  side is the captured BITMAP itself; the dust flies off its left
     *  edge (the sparse-dots-only corpse: the page showed THROUGH the
     *  dust from the first frame — the white strip under a disintegrating
     *  bar). [base] carries the capture; null = particles fly alone. */
    private static void runSnap(final ViewGroup host, final View target,
                                final List<Particle> ps, final long durMs,
                                final Runnable end, final Bitmap base) {
        final Paint paint = new Paint(Paint.ANTI_ALIAS_FLAG);
        // v1.4.37-beta30 (P12): the base slice's fading brush
        final Paint slicePaint = new Paint();
        final float[] frac = {0f};
        final int w = target.getWidth(), h = target.getHeight();
        if (w <= 0 || h <= 0) {
            if (base != null) base.recycle();
            if (end != null) end.run();
            return;
        }
        // v1.4.37-beta20 (P2) — ONE DUST PER HOST: a previous overlay on
        // the same host (a double-tap close, the overlays sweep) is
        // removed first — two animators over one host was the "many
        // times" corpse's second half.
        for (int i = host.getChildCount() - 1; i >= 0; i--) {
            View c = host.getChildAt(i);
            Object t = c.getTag(R.id.transition_dust);
            if (t instanceof Boolean) {
                try { host.removeView(c); } catch (Throwable ignored) {}
            }
        }
        // THE FRONT: the rightmost sample's delay marks the sweep's end —
        // the slice edge rides the same law the delays were built on.
        float md = 0f;
        for (Particle p : ps) if (p.delay > md) md = p.delay;
        final float maxDelay = md;
        final View ov = new View(host.getContext()) {
            @Override
            protected void onDraw(Canvas c) {
                float t = frac[0] * (durMs / 1000f);
                // v1.4.37-beta30 (P12) — THE RECTANGLE KILL (the field:
                // the white/black rectangle near the bottom while
                // scrolling is back): the wipe front used to START at
                // zero with the slice at FULL alpha — under scroll jank
                // (the animator's frames starved by the scrolling
                // Choreographer) the first draws held the whole solid
                // bar bitmap in place and read as a frozen white/black
                // RECTANGLE at the bottom edge. Two laws: the front
                // starts 22 percent in (the first visible frame is
                // already dissolving, never a solid block), and the
                // slice's OWN alpha fades to zero by the storm's first
                // 30 percent — a dropped-frame burst can never park a
                // solid rectangle, because the next frame that does land
                // computes a low alpha from time, not from luck.
                int frontX = base != null && maxDelay > 0f
                        ? (int) Math.min(w, w * (0.22f + 0.78f
                                * (t * 1000f / maxDelay))) : w;
                if (base != null && !base.isRecycled() && frontX < w) {
                    int sliceA = 255;
                    try {
                        float k = t / (0.30f * durMs / 1000f);
                        if (k > 1f) k = 1f;
                        sliceA = (int) (255f * (1f - k));
                    } catch (Throwable ignored) {}
                    if (sliceA > 0) {
                        slicePaint.setAlpha(sliceA);
                        c.drawBitmap(base, new Rect(frontX, 0, w, h),
                                new Rect(frontX, 0, w, h), slicePaint);
                    }
                }
                for (Particle p : ps) {
                    float lt = t - p.delay / 1000f;
                    if (lt <= 0f) {
                        // not yet dust: the bitmap slice holds the pixel
                        // (the slice IS the seam — no sparse dots)
                        continue;
                    }
                    float lf = Math.min(1f, lt / 0.42f);   // each particle's flight
                    if (lf >= 1f) continue;
                    paint.setColor((Math.round(lf * 255f) << 24) | (p.color & 0xFFFFFF));
                    float x = p.x0 + p.vx * lt;
                    float y = p.y0 + p.vy * lt - 30f * lt * lt;   // slight lift, then fade
                    c.drawCircle(x, y, (p.size / 2f) * (1f - 0.5f * lf), paint);
                }
            }
        };
        ov.setWillNotDraw(false);
        // dust never eats a tap
        ov.setClickable(false);
        ov.setFocusable(false);
        ov.setTag(R.id.transition_dust, Boolean.TRUE);
        final android.widget.FrameLayout.LayoutParams nlp =
                new android.widget.FrameLayout.LayoutParams(w, h);
        final int[] off = offsetIn(target, host);
        nlp.leftMargin = off[0];
        nlp.topMargin = off[1];
        try {
            host.addView(ov, nlp);
        } catch (Throwable t) {
            if (base != null) base.recycle();
            if (end != null) end.run();
            return;
        }
        final ValueAnimator an = ValueAnimator.ofFloat(0f, 1f);
        an.setDuration(durMs);
        an.addUpdateListener(a -> {
            frac[0] = (Float) a.getAnimatedValue();
            ov.invalidate();
        });
        an.addListener(new android.animation.AnimatorListenerAdapter() {
            @Override public void onAnimationEnd(android.animation.Animator a) {
                try { host.removeView(ov); } catch (Throwable ignored) {}
                if (base != null) { try { base.recycle(); } catch (Throwable ignored) {} }
                if (end != null) end.run();
            }
        });
        an.start();
    }
}
