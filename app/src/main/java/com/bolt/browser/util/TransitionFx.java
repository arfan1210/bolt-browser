package com.bolt.browser.util;

import android.animation.ValueAnimator;
import android.app.Dialog;
import android.content.Context;
import android.graphics.Bitmap;
import android.graphics.Canvas;
import android.graphics.Paint;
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
 *    WIPE LAW (the maintainer's ask: "disintigrate like wipe animation
 *    from left to right wipe disintigrate or other orientation combo …
 *    not the entire thing just disintigrate like a blast"): the stagger
 *    wave no longer explodes the whole panel at once — a wipe front
 *    sweeps LEFT-TO-RIGHT across the target, each particle's leave-time
 *    derives from its position along that axis (the left edge leaves
 *    first, the right edge last) and the drift blows ALONG the wipe
 *    (rightward wind + a slight lift), so the panel visibly peels away
 *    side-to-side like dust in a wind, the wipe shape, not a blast.
 *
 * THE GEOMETRY LAW: the particle overlay is added to the target's OWN
 * parent, laid out EXACTLY over the target (same left/top/size, same
 * translation) — so the particles live in the target's own local
 * coordinate space and no screen-to-window math (which varies by window
 * gravity and Android version) can ever misplace them. A mid-drag sheet
 * disintegrates exactly where the finger left it.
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
     *  "make the disintegrated particles smaller"). */
    private static final int SHEET_CAP = 1440;
    private static final int BAR_CAP = 560;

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
     * laid out over its own frame, hide the real view the same frame the
     * dust lands, run the disintegration, then dismiss the dialog.
     * [target] may be the sheet's content view OR the dialog's decor (the
     * router passes the decor): a decor has no parent, so the overlay
     * rides INSIDE it, positioned over — and hiding — its content frame
     * (hiding the decor itself would hide the dust with it).
     *
     * v1.4.37-beta20 (P2) — THE PANEL-ONLY LAW (the field report: "is
     * buggy and disintegrates the entire screen many times instead of the
     * specific elements/menu"). THE CORPSES: (a) the decor-case anchor
     * was the window's CONTENT FRAME — on a full-screen dialog window
     * (and on any Android build that sizes the decor full-screen for a
     * wrap-content window) the raster and the overlay covered the whole
     * screen, not the menu; (b) the overlay's LayoutParams propagated the
     * target's OWN params — MATCH_PARENT values widened the dust layer to
     * the whole window even when the anchor was measured small. THE LAW:
     * the anchor is the DEEPEST visible child chain — the actual panel
     * (the SwipeDismissLayout's child, or the first visible child of the
     * content frame) — and the overlay is ALWAYS built from the target's
     * MEASURED width/height at its left/top offset, never from its
     * LayoutParams. The veil/dim layers that ride the decor never enter
     * the raster again.
     */
    public static void snapDismiss(final Dialog d, View target) {
        try {
            View anchor = deepestPanel(target);
            ViewGroup parent = parentOf(anchor);
            if (parent == null) {
                // anchor is a root view (the decor): the dust rides inside it
                anchor = deepestPanel(anchor);
                parent = (ViewGroup) target;
            }
            List<Particle> ps = sample(anchor, SHEET_CAP, 260f);
            if (parent == null || ps == null || ps.isEmpty()) { d.dismiss(); return; }
            runSnap(parent, anchor, ps, 700L, () -> {
                try { d.dismiss(); } catch (Throwable ignored) {}
            });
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
                if (gone != null) gone.run();
                return;
            }
            if (topBar != null && topBar.getVisibility() == View.VISIBLE
                    && topBar.getWidth() > 0) {
                List<Particle> ps = sample(topBar, BAR_CAP, 150f);
                ViewGroup p = parentOf(topBar);
                if (ps != null && !ps.isEmpty() && p != null)
                    runSnap(p, topBar, ps, 560L, null);
            }
            if (bottomBar != null && bottomBar.getVisibility() == View.VISIBLE
                    && bottomBar.getWidth() > 0) {
                List<Particle> ps = sample(bottomBar, BAR_CAP, 150f);
                ViewGroup p = parentOf(bottomBar);
                if (ps != null && !ps.isEmpty() && p != null)
                    runSnap(p, bottomBar, ps, 560L, null);
            }
            lastBarSnap = now;
            if (gone != null) gone.run();
        } catch (Throwable t) {
            if (gone != null) gone.run();
        }
    }

    /** the bar-dust cooldown stamp (one storm per window). */
    private static volatile long lastBarSnap = 0L;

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
    private static List<Particle> sample(View v, int cap, float spanMs) {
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
            bmp.recycle();
            return out;
        } catch (Throwable t) {
            return null;
        }
    }

    /** the overlay: ONE view laid out exactly over [target] (same left,
     *  top, MEASURED size AND translation), ONE animator, removed at the
     *  end. v1.4.37-beta20 (P2) — THE MEASURED-GEOMETRY LAW: the overlay's
     *  LayoutParams are built ONLY from the target's measured
     *  getWidth()/getHeight() — the target's OWN LayoutParams (MATCH_PARENT
     * forms) are NEVER propagated (the full-screen-overlay corpse of the
     * panel-only law). */
    private static void runSnap(final ViewGroup parent, final View target,
                                final List<Particle> ps, final long durMs,
                                final Runnable end) {
        final Paint paint = new Paint(Paint.ANTI_ALIAS_FLAG);
        final float[] frac = {0f};
        final int w = target.getWidth(), h = target.getHeight();
        if (w <= 0 || h <= 0) {
            if (end != null) end.run();
            return;
        }
        // v1.4.37-beta20 (P2) — ONE DUST PER PARENT: a previous overlay on
        // the same parent (a double-tap close, the overlays sweep) is
        // removed first — two animators over one parent was the "many
        // times" corpse's second half.
        for (int i = parent.getChildCount() - 1; i >= 0; i--) {
            View c = parent.getChildAt(i);
            Object t = c.getTag(R.id.transition_dust);
            if (t instanceof Boolean) {
                try { parent.removeView(c); } catch (Throwable ignored) {}
            }
        }
        final View ov = new View(parent.getContext()) {
            @Override
            protected void onDraw(Canvas c) {
                float t = frac[0] * (durMs / 1000f);
                for (Particle p : ps) {
                    float lt = t - p.delay / 1000f;
                    if (lt <= 0f) {
                        // not yet dust: keep the pixel in place (seamless start)
                        paint.setColor(p.color);
                        c.drawCircle(p.x0, p.y0, p.size / 2f, paint);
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
        final ViewGroup.LayoutParams nlp =
                new ViewGroup.MarginLayoutParams(w, h);
        ((ViewGroup.MarginLayoutParams) nlp).leftMargin = target.getLeft();
        ((ViewGroup.MarginLayoutParams) nlp).topMargin = target.getTop();
        try {
            parent.addView(ov, nlp);
        } catch (Throwable t) {
            if (end != null) end.run();
            return;
        }
        ov.setTranslationX(target.getTranslationX());
        ov.setTranslationY(target.getTranslationY());
        final ValueAnimator an = ValueAnimator.ofFloat(0f, 1f);
        an.setDuration(durMs);
        an.addUpdateListener(a -> {
            frac[0] = (Float) a.getAnimatedValue();
            ov.invalidate();
        });
        an.addListener(new android.animation.AnimatorListenerAdapter() {
            @Override public void onAnimationEnd(android.animation.Animator a) {
                try { parent.removeView(ov); } catch (Throwable ignored) {}
                if (end != null) end.run();
            }
        });
        an.start();
    }
}
