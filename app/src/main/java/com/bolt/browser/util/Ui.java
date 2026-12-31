package com.bolt.browser.util;

import android.animation.ValueAnimator;
import android.app.Activity;
import android.app.Dialog;
import android.content.Context;
import android.content.Intent;
import android.content.res.ColorStateList;
import android.graphics.Canvas;
import android.graphics.Color;
import android.graphics.Paint;
import android.graphics.RectF;
import android.graphics.Typeface;
import android.graphics.drawable.GradientDrawable;
import android.graphics.drawable.RippleDrawable;
import android.net.Uri;
import android.view.Gravity;
import android.view.View;
import android.view.ViewGroup;
import android.view.Window;
import android.widget.Button;
import android.widget.EditText;
import android.widget.FrameLayout;
import android.widget.ImageView;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;

import com.bolt.browser.R;

/**
 * v1.3.34 — THE MODERN COMPONENT KIT.
 *
 * Field report on v1.3.33: "the consistency does not flow to everywhere in the
 * app, like the tabs, deep settings, random pop up menues, they all lack
 * polish and look early 2000 era windows xp style."
 *
 * Root causes (what actually made it look XP-era — all fixed here):
 *  1. {@code android.widget.Switch} — the Holo-era control (thin track, tiny
 *     thumb, gray/green) was used everywhere. This kit's ModernSwitch is a
 *     hand-drawn Material-3-style switch: 44x26 pill track, thumb that grows
 *     16→22dp, animated, runtime-accent aware.
 *  2. Bare 22dp gray icons floating next to text. Every modern settings UI
 *     (Google Settings, LibreTube, MJ PDF) puts icons in soft tinted
 *     containers — {@link #iconContainer}.
 *  3. Values rendered as plain colored text → now pill chips
 *     ({@link #valueChip}).
 *  4. Choice dialogs = default AppCompat radio lists → now bottom sheets
 *     with grab handles and accent radio dots ({@link #choiceSheet}).
 *  5. Bold-everything typography → Plus Jakarta Sans: semibold titles,
 *     regular body, 22sp screen headers ({@link #medium()}).
 *
 * Everything resolves the SAME theme attrs the XML uses (via Fx), so all six
 * skins stay consistent — glass (Aura) gets translucent fills + hairline rims
 * automatically where it matters.
 */
public class Ui {

    private Ui() {}

    private static volatile Typeface sMedium;
    private static volatile Typeface sBold;
    private static volatile Typeface sMono;

    /** Load the AI Studio typography once, before activities create views. */
    public static void init(Context context) {
        if (sMedium == null) {
            try { sMedium = androidx.core.content.res.ResourcesCompat.getFont(
                    context.getApplicationContext(), R.font.plus_jakarta_sans_600); }
            catch (Throwable ignored) { /* use the platform fallback below */ }
        }
        if (sBold == null) {
            try { sBold = androidx.core.content.res.ResourcesCompat.getFont(
                    context.getApplicationContext(), R.font.plus_jakarta_sans_700); }
            catch (Throwable ignored) { /* use the platform fallback below */ }
        }
        if (sMono == null) {
            try { sMono = androidx.core.content.res.ResourcesCompat.getFont(
                    context.getApplicationContext(), R.font.jetbrains_mono_400); }
            catch (Throwable ignored) { /* use the platform fallback below */ }
        }
    }

    /** Plus Jakarta Sans semibold, matching the AI Studio UI headings. */
    public static Typeface medium() {
        Typeface typeface = sMedium;
        return typeface != null ? typeface : Typeface.create("sans-serif-medium", Typeface.NORMAL);
    }

    /** Plus Jakarta Sans bold, for the few labels that intentionally use a heavy weight. */
    public static Typeface bold() {
        Typeface typeface = sBold;
        return typeface != null ? typeface : Typeface.DEFAULT_BOLD;
    }

    /** JetBrains Mono for code, tokens, and other monospaced data. */
    public static Typeface mono() {
        Typeface typeface = sMono;
        return typeface != null ? typeface : Typeface.MONOSPACE;
    }

    /** Light skins get elevation shadows (they read on light backgrounds);
     *  dark skins rely on surface contrast (shadows are invisible there),
     *  glass relies on its rim. */
    public static boolean wantShadows(Context c) {
        int s = Fx.skinStyle(c);
        if (s == 3) return true;                 // Origins (warm light)
        return s == 0 && !Prefs.get(c).isDark(); // Classic light
    }

    // ---------------------------------------------------------------- modern switch

    /** callback for ModernSwitch */
    public interface OnToggle { void onToggle(boolean on); }

    /**
     * A Material-3-style switch drawn entirely in code (no drawable sizing
     * pitfalls, runtime-accent aware, animated). 44x26dp pill track, thumb
     * grows 16→22dp when on, ~180ms settle animation.
     */
    public static class ModernSwitch extends View {
        private boolean checked;
        private float pos;              // 0 = off, 1 = on (animated)
        private ValueAnimator anim;
        private OnToggle listener;

        public ModernSwitch(Context c) {
            super(c);
            setClickable(true);
            setContentDescription("toggle");
            // v1.3.36: light haptic tick on every toggle (pref-gated in tap)
            setOnClickListener(v -> {
                tap(v);
                toggle(true);
            });
        }

        public void setOnToggleListener(OnToggle l) { listener = l; }

        /** programmatic set WITHOUT callback (bind/restore) */
        public ModernSwitch setCheckedIm(boolean on) {
            checked = on;
            pos = on ? 1f : 0f;
            anim = null;
            invalidate();
            return this;
        }

        public boolean isChecked() { return checked; }

        public void toggle(boolean animate) {
            setChecked(!checked, animate);
            if (listener != null) listener.onToggle(checked);
        }

        /** programmatic set WITH callback */
        public void setChecked(boolean on, boolean animate) {
            checked = on;
            if (!animate || !isAttachedToWindow()) {
                pos = on ? 1f : 0f;
                invalidate();
                return;
            }
            if (anim != null) anim.cancel();
            float from = pos, to = on ? 1f : 0f;
            // v1.4.37-beta8 (P3): the Motion tier scales the thumb glide
            // (base 170ms x distance); the Off tier snaps the position
            long m = Motion.ms(getContext(), (long) (170 * (1 + Math.abs(to - from))));
            if (m <= 0L) {
                pos = to;
                invalidate();
                return;
            }
            anim = ValueAnimator.ofFloat(from, to);
            anim.setDuration(m);
            anim.setInterpolator(new android.view.animation.DecelerateInterpolator(1.6f));
            anim.addUpdateListener(a -> {
                pos = (float) a.getAnimatedValue();
                invalidate();
            });
            anim.start();
        }

        @Override
        protected void onMeasure(int ws, int hs) {
            setMeasuredDimension(Fx.dp(getContext(), 52), Fx.dp(getContext(), 30));
        }

        @Override
        protected void onDraw(Canvas cv) {
            Context c = getContext();
            float w = getWidth(), h = getHeight();
            float tw = Fx.dp(c, 44), th = Fx.dp(c, 26);
            float left = (w - tw) / 2f, top = (h - th) / 2f;
            RectF track = new RectF(left, top, left + tw, top + th);

            int accent = Fx.accent(c);
            int offTrack = blend(Fx.surface2(c), Fx.outline(c), 0.6f);
            int offThumb = Fx.tint(c);
            int trackCol = blend(offTrack, accent, pos);
            // v1.3.35: thumb contrast follows the ON track — a LIGHT accent
            // (Mono paper, pale wallpaper) gets a DARK thumb, or the switch
            // reads as one white pill
            int onThumb = androidx.core.graphics.ColorUtils.calculateLuminance(accent) > 0.55
                    ? 0xFF101014 : Color.WHITE;
            int thumbCol = blend(offThumb, onThumb, pos);
            float thumbD = Fx.dp(c, 16) + pos * Fx.dp(c, 6);

            Paint p = new Paint(Paint.ANTI_ALIAS_FLAG);
            // track
            p.setColor(trackCol);
            cv.drawRoundRect(track, th / 2f, th / 2f, p);
            // thumb (inset 2dp from track ends at each extreme)
            float inset = Fx.dp(c, 2);
            float x0 = left + inset, x1 = left + tw - inset - thumbD;
            float tx = x0 + (x1 - x0) * pos;
            float ty = top + (th - thumbD) / 2f;
            p.setColor(thumbCol);
            cv.drawRoundRect(new RectF(tx, ty, tx + thumbD, ty + thumbD),
                    thumbD / 2f, thumbD / 2f, p);
        }

        private static int blend(int a, int b, float t) {
            return androidx.core.graphics.ColorUtils.blendARGB(a, b, t);
        }
    }

    /** factory: a modern switch, optionally with listener + initial state */
    public static ModernSwitch modernSwitch(Context c, boolean checked, OnToggle l) {
        ModernSwitch s = new ModernSwitch(c);
        s.setCheckedIm(checked);
        s.setOnToggleListener(l);
        return s;
    }

    // ---------------------------------------------------------------- icon containers

    /**
     * v1.3.35 — the Mono "thicker monoline icons" trick: a LayerDrawable of
     * the SAME vector drawn twice, the second copy offset ~1dp down-right.
     * Where the copies overlap, the stroke doubles — an optical BOLD weight
     * with zero bundled icon assets. Applied automatically by iconify()/
     * iconContainer() on the flat skin; safe on any ImageView (the tint
     * filter applies to every layer).
     */
    public static void embolden(ImageView iv) {
        try {
            android.graphics.drawable.Drawable d = iv.getDrawable();
            if (d == null) return;
            android.graphics.drawable.Drawable base = d.mutate();
            android.graphics.drawable.Drawable copy =
                    base.getConstantState() != null ? base.getConstantState().newDrawable().mutate() : null;
            if (copy == null) return;
            android.graphics.drawable.LayerDrawable ld =
                    new android.graphics.drawable.LayerDrawable(
                            new android.graphics.drawable.Drawable[]{base, copy});
            int off = Math.max(1, Fx.dp(iv.getContext(), 1));
            // layer 1 sits at (off, off), marginally smaller — all-POSITIVE
            // insets so no drawable-layering edge cases
            ld.setLayerInset(1, off, off, 0, 0);
            iv.setImageDrawable(ld);
        } catch (Throwable ignored) {}
    }

    /** the skin-aware icon treatment: embolden on the flat (Mono) skin. */
    public static void skinIcon(ImageView iv) {
        if (iv != null && Fx.isFlat(iv.getContext())) embolden(iv);
    }

    /**
     * The modern-settings icon treatment: a 40dp rounded-square container
     * (per-skin radius) with the 22dp icon inside. accentStyle=true → soft
     * accent fill + accent icon (Google Settings / LibreTube look; the
     * runtime accent applies); false → neutral surface2 fill + tint icon
     * (calmer, for menus). Glass skin gets translucent fills + hairline rim.
     * Mono gets the emboldened (thicker) icon.
     */
    public static FrameLayout iconContainer(Context c, int iconRes, boolean accentStyle) {
        int box = Fx.dp(c, 40), icon = Fx.dp(c, 22), radius = Fx.dp(c, Fx.iconRadius(c));
        FrameLayout fl = new FrameLayout(c);
        GradientDrawable g = new GradientDrawable();
        g.setCornerRadius(radius);
        int fill, iconTint;
        if (accentStyle) {
            fill = Fx.accentSoft(c);
            iconTint = Fx.accentText(c);
        } else {
            fill = Fx.surface2(c);
            iconTint = Fx.tint(c);
        }
        g.setColor(fill);
        // v1.3.45: dark-glass shells carry a brighter rim (0x29 -> 0x40) so
        // the icon buttons stay outlined over the smoked glass (field:
        // "make the buttons more visible").
        if (Fx.isGlass(c))
            g.setStroke(Math.max(1, Fx.dp(c, 1)),
                    com.bolt.browser.util.Prefs.get(c).isDark() ? 0x40FFFFFF : 0x291B1B2E);
        fl.setBackground(g);
        ImageView iv = new ImageView(c);
        iv.setImageResource(iconRes);
        iv.setColorFilter(iconTint);
        if (Fx.isFlat(c)) embolden(iv);
        FrameLayout.LayoutParams lp = new FrameLayout.LayoutParams(icon, icon, Gravity.CENTER);
        fl.addView(iv, lp);
        fl.setLayoutParams(new ViewGroup.LayoutParams(box, box));
        return fl;
    }

    /** restyle an XML-declared ImageView in place as an icon container
     *  (bg + padding + tint), keeping the layout around it untouched.
     *  v1.4.37-beta50 — the pad SCALES to the view's real size (the old
     *  fixed (42−22)/2 = 10dp pad crushed a 32dp container to a 12dp
     *  glyph — the QS Workspaces "tiny icon inside the colour" field).
     *  Default glyph stays 22dp; pass [glyphDp] for a fatter mark. */
    public static void iconify(ImageView iv, boolean accentStyle) {
        iconify(iv, accentStyle, 22);
    }

    /** size-aware iconify — [glyphDp] is the desired mark inside the box. */
    public static void iconify(ImageView iv, boolean accentStyle, int glyphDp) {
        Context c = iv.getContext();
        GradientDrawable g = new GradientDrawable();
        g.setCornerRadius(Fx.dp(c, Fx.iconRadius(c)));
        g.setColor(accentStyle ? Fx.accentSoft(c) : Fx.surface2(c));
        if (Fx.isGlass(c))
            g.setStroke(Math.max(1, Fx.dp(c, 1)),
                    com.bolt.browser.util.Prefs.get(c).isDark() ? 0x40FFFFFF : 0x291B1B2E);
        iv.setBackground(g);
        int size = iv.getWidth();
        if (size <= 0 && iv.getLayoutParams() != null && iv.getLayoutParams().width > 0)
            size = iv.getLayoutParams().width;
        if (size <= 0) size = Fx.dp(c, 42);
        int glyph = Fx.dp(c, glyphDp);
        int pad = Math.max(Fx.dp(c, 2), (size - glyph) / 2);
        iv.setPadding(pad, pad, pad, pad);
        iv.setColorFilter(accentStyle ? Fx.accentText(c) : Fx.tint(c));
        if (Fx.isFlat(c)) embolden(iv);
        // v1.4.37-beta83 (P0) — the icon funnel: every iconified view gets
        // the observe-only press observer (a no-op on the non-clickable
        // ones — the guard inside attach answers that)
        PressFx.attach(iv);
    }

    // ---------------------------------------------------------------- chips & labels

    /** a value shown as a modern pill chip (soft accent bg, accent text) */
    public static TextView valueChip(Context c, String text) {
        TextView v = new TextView(c);
        v.setText(text);
        v.setTextColor(Fx.accentText(c));
        v.setTextSize(13);
        v.setTypeface(medium());
        v.setSingleLine(true);
        v.setEllipsize(android.text.TextUtils.TruncateAt.END);
        GradientDrawable g = new GradientDrawable();
        g.setColor(Fx.accentSoft(c));
        g.setCornerRadius(Fx.dp(c, 999));
        v.setBackground(g);
        int h = Fx.dp(c, 10), vv = Fx.dp(c, 4);
        v.setPadding(h, vv, h, vv);
        v.setMaxWidth(Fx.dp(c, 150));
        return v;
    }

    // ---------------------------------------------------------------- v1.3.35 rows + empty states

    /**
     * The modern card row background, per-skin: ripple over a surface card
     * with a hairline outline and the SKIN'S SIGNATURE corner radius
     * (Mono sharp 8dp, Origins soft 24dp, …). Replaces the fixed-16dp
     * bg_row.xml wherever rows are styled in code.
     */
    public static RippleDrawable rowBg(Context c) {
        GradientDrawable card = new GradientDrawable();
        card.setCornerRadius(Fx.dp(c, Fx.radius(c)));
        if (Fx.isGlass(c)) {
            boolean dark = Prefs.get(c).isDark();
            card.setColor(dark ? 0xE6141420 : 0xE6F7F8FC);
            card.setStroke(Math.max(1, Fx.dp(c, 1)), dark ? 0x29FFFFFF : 0x291B1B2E);
        } else {
            card.setColor(Fx.surface(c));
            card.setStroke(Math.max(1, Fx.dp(c, 1)), Fx.outline(c));
        }
        GradientDrawable mask = new GradientDrawable();
        mask.setCornerRadius(Fx.dp(c, Fx.radius(c)));
        mask.setColor(0xFFFFFFFF);
        return new RippleDrawable(ColorStateList.valueOf(0x33888888), card, mask);
    }

    /**
     * The modern EMPTY STATE (v1.3.35's "empty-state art pass"): a big soft
     * icon medallion, a medium title, and a dim one-liner — the Google-apps
     * "nothing here yet" moment instead of a lone gray line of text.
     */
    public static LinearLayout emptyState(Context c, int iconRes, String title, String sub) {
        LinearLayout col = new LinearLayout(c);
        col.setOrientation(LinearLayout.VERTICAL);
        col.setGravity(Gravity.CENTER_HORIZONTAL);
        col.setPadding(Fx.dp(c, 24), Fx.dp(c, 46), Fx.dp(c, 24), Fx.dp(c, 46));

        // 64dp medallion: soft accent circle + accent icon
        int med = Fx.dp(c, 64);
        FrameLayout fl = new FrameLayout(c);
        GradientDrawable g = new GradientDrawable();
        g.setShape(GradientDrawable.OVAL);
        g.setColor(Fx.accentSoft(c));
        fl.setBackground(g);
        ImageView iv = new ImageView(c);
        iv.setImageResource(iconRes);
        iv.setColorFilter(Fx.accentText(c));
        if (Fx.isFlat(c)) embolden(iv);
        fl.addView(iv, new FrameLayout.LayoutParams(Fx.dp(c, 30), Fx.dp(c, 30), Gravity.CENTER));
        col.addView(fl, new LinearLayout.LayoutParams(med, med));

        TextView t = new TextView(c);
        t.setText(title);
        // v1.4.37-beta17 (P6): 17sp was a size between the 16 and 18
        // rungs, used nowhere else — the empty-state title rides the 16
        t.setTextSize(16);
        t.setTypeface(medium());
        t.setTextColor(Fx.txt(c));
        t.setGravity(Gravity.CENTER);
        LinearLayout.LayoutParams tlp = new LinearLayout.LayoutParams(-1, -2);
        tlp.topMargin = Fx.dp(c, 16);
        col.addView(t, tlp);

        if (sub != null) {
            TextView s = new TextView(c);
            s.setText(sub);
            s.setTextSize(14);
            s.setTextColor(Fx.dim(c));
            s.setGravity(Gravity.CENTER);
            LinearLayout.LayoutParams slp = new LinearLayout.LayoutParams(-1, -2);
            slp.topMargin = Fx.dp(c, 6);
            col.addView(s, slp);
        }
        return col;
    }

    /** grouped-settings section label (dim, medium) — v1.4.37-beta17
     *  (P2): the one-rhythm law — a PURE TEXT component; the air rides
     *  every caller's own margins (38 above a label, 16 to its content). */
    public static TextView sectionLabel(Context c, String text) {
        TextView v = new TextView(c);
        v.setText(text);
        v.setTextSize(14);
        v.setTypeface(medium());
        // beta52 — section headers ride the theme accent (the field: menus
        // like site settings and the 3-dot were "colour deaf").
        v.setTextColor(Fx.accentText(c));
        // v1.4.37-beta17 (P2) — THE ONE-RHYTHM LIST LAW (the maintainer's
        // field ask: "make the line spaces between the lists a bit more
        // consistent in the deep settings"). THE CORPSE: the label carried
        // its section air INSIDE its own padding (beta16: 30/10dp) while
        // every caller ALSO carried margins — so the air between two
        // lists depended on WHOSE margins landed (BaseList's ~17dp vs the
        // zen screens' 68dp — the same "list gap" reading wildly different
        // on different screens). THE LAW: the label is now a PURE TEXT
        // component (a 2dp optical padding only) and EVERY caller owns
        // its air explicitly — the shared rhythm: 38dp above a label (the
        // inter-list air, GAP_SECTION), 16dp from the label to its first
        // row (GAP_ITEM, the same air as between rows — the beta16
        // label→row 32dp doubled-gap corpse dies with it).
        v.setPadding(Fx.dp(c, 6), Fx.dp(c, 2), Fx.dp(c, 6), Fx.dp(c, 2));
        return v;
    }

    // ---------------------------------------------------------------- v1.3.36 additions

    /**
     * v1.3.36 — a light haptic tick on key interactions (switches, tab
     * closes, menu picks, the FAB). performHapticFeedback respects the
     * system-wide "touch feedback" setting, so this never buzzes for users
     * who disabled haptics globally; the in-app toggle is the second gate.
     */
    public static void tap(View v) {
        try {
            if (v == null || v.getContext() == null) return;
            if (!Prefs.get(v.getContext()).haptics()) return;
            v.performHapticFeedback(android.view.HapticFeedbackConstants.VIRTUAL_KEY);
        } catch (Throwable ignored) {}
    }

    /**
     * v1.3.36 — the TOP-ANCHORED sheet background (the omnibox): the mirror
     * of sheetBg — rounded BOTTOM corners, hangs from the top edge like a
     * dropdown instead of a bottom sheet.
     */
    public static GradientDrawable sheetTopBg(Context c) {
        GradientDrawable g = new GradientDrawable();
        int r = Fx.dp(c, Math.min(28, Fx.radius(c) + 4));
        g.setCornerRadii(new float[]{0, 0, 0, 0, r, r, r, r});
        if (Fx.isGlass(c)) {
            boolean dark = Prefs.get(c).isDark();
            g.setColor(dark ? 0xF2141420 : 0xF2F7F8FC);
            g.setStroke(Math.max(1, Fx.dp(c, 1)), dark ? 0x29FFFFFF : 0x291B1B2E);
        } else {
            g.setColor(Fx.surface(c));
            if (wantShadows(c)) g.setStroke(Math.max(1, Fx.dp(c, 1)), Fx.outline(c));
        }
        return g;
    }

    /** handle on a shown snackbar; dismiss() removes it early. */
    public interface Snack {
        void dismiss();
    }

    /** v1.4.6 — THE UNDO WINDOW (the user's ask: "add an undo toast for
     *  like 3-4 seconds of deleting anything"). Every undo snackbar across
     *  the app carries this one duration — tabs, shortcuts, folders,
     *  bookmarks, saved pages, watch-later — so the escape hatch feels
     *  like ONE feature, not per-surface accidents. */
    public static final long UNDO_MS = 3500L;

    /** the plain info snackbar (5 s, no expiry hook). */
    public static Snack snackbar(final Activity a,
            String message, String action, final Runnable onAction) {
        return snackbar(a, message, action, onAction, 5000L, null);
    }

    /**
     * v1.4.6 — the DURATION + EXPIRY overload: the bar leaves after [ms]
     *  on its own, and when it leaves WITHOUT the action being tapped,
     *  [onExpire] runs — the hook a soft delete needs (the trash file is
     *  only really deleted once the undo window closes). Every undo
     *  surface passes Ui.UNDO_MS.
     */
    public static Snack snackbar(final Activity a,
            String message, String action, final Runnable onAction,
            long ms, final Runnable onExpire) {
        final ViewGroup parent = (ViewGroup) a.findViewById(android.R.id.content);
        final LinearLayout bar = new LinearLayout(a);
        bar.setOrientation(LinearLayout.HORIZONTAL);
        bar.setGravity(Gravity.CENTER_VERTICAL);
        int ph = Fx.dp(a, 18), pv = Fx.dp(a, 12);
        bar.setPadding(ph, pv, ph, pv);
        GradientDrawable g = new GradientDrawable();
        g.setCornerRadius(Fx.dp(a, 999));
        // dark ink pill on light skins, elevated surface on dark — reads on
        // any content behind it either way
        if (Prefs.get(a).isDark()) {
            g.setColor(Fx.surface(a));
            g.setStroke(Math.max(1, Fx.dp(a, 1)), Fx.outline(a));
        } else {
            g.setColor(0xFF23242B);
        }
        bar.setBackground(g);
        if (wantShadows(a)) bar.setElevation(Fx.dp(a, 6));

        TextView msg = new TextView(a);
        msg.setText(message);
        msg.setTextSize(15);
        // v1.4.37-beta28 (P5) — THE TAB-THICKNESS LAW (the field report:
        // "the undo toast that appears after closing tabs can sometimes
        // take up half of screen for huge urls, that is ugly and breaks
        // immersion, so standardise the size to be around as thick as a
        // tab at most"): the message NEVER wraps — one line, middle-
        // ellipsized (a huge URL keeps its domain and its tail, the two
        // halves a closed tab is recognized by), and the pill stays as
        // thick as a tab card whatever the text.
        msg.setMaxLines(1);
        msg.setEllipsize(android.text.TextUtils.TruncateAt.MIDDLE);
        msg.setSingleLine(true);
        msg.setTextColor(Prefs.get(a).isDark() ? Fx.txt(a) : 0xFFEDEFF2);
        bar.addView(msg, new LinearLayout.LayoutParams(0, -2, 1f));

        final Runnable[] kill = new Runnable[1];
        final boolean[] acted = {false};   // v1.4.6: expiry only fires untapped
        if (action != null) {
            TextView act = new TextView(a);
            act.setText(action);
            act.setTextSize(15);
            act.setTypeface(medium());
            act.setTextColor(Fx.accentText(a));
            act.setPadding(Fx.dp(a, 12), 0, 0, 0);
            act.setOnClickListener(v -> {
                Ui.tap(v);
                acted[0] = true;
                if (kill[0] != null) kill[0].run();
                try { onAction.run(); } catch (Throwable ignored) {}
            });
            bar.addView(act, new LinearLayout.LayoutParams(-2, -2));
        }

        FrameLayout.LayoutParams lp = new FrameLayout.LayoutParams(-1, -2);
        lp.gravity = Gravity.BOTTOM;
        lp.leftMargin = Fx.dp(a, 16);
        lp.rightMargin = Fx.dp(a, 16);
        lp.bottomMargin = Fx.dp(a, 76);   // clears the bottom bar / sheet
        bar.setTranslationY(Fx.dp(a, 40));
        bar.setAlpha(0f);
        parent.addView(bar, lp);
        // v1.4.37-beta8 (P3): the Motion tier owns the bar's glide (Off
        // lands it directly — a toast never depends on its animation)
        long inMs = Motion.ms(a, 200L);
        if (inMs <= 0L) {
            bar.setTranslationY(0f);
            bar.setAlpha(1f);
        } else {
            bar.animate().translationY(0f).alpha(1f).setDuration(inMs)
                    .setInterpolator(new android.view.animation.DecelerateInterpolator()).start();
        }

        final boolean[] gone = {false};
        final Runnable remove = () -> {
            if (gone[0]) return;
            gone[0] = true;
            // v1.4.6 — THE EXPIRY HOOK: the bar leaves without the action
            // tapped = the undo window closed (or dismiss() was called):
            // the soft delete may finalize now
            if (!acted[0] && onExpire != null) {
                try { onExpire.run(); } catch (Throwable ignored) {}
            }
            long outMs = Motion.ms(a, 180L);
            if (outMs <= 0L) {
                try { parent.removeView(bar); } catch (Throwable ignored) {}
            } else {
                bar.animate().translationY(Fx.dp(a, 40)).alpha(0f).setDuration(outMs)
                        .withEndAction(() -> {
                            try { parent.removeView(bar); } catch (Throwable ignored) {}
                        }).start();
            }
        };
        kill[0] = remove;
        bar.postDelayed(remove, ms);
        return remove::run;
    }

    /** screen-title TextView (22sp medium — the Google apps header scale) */
    public static TextView screenTitle(Context c, String text) {
        TextView v = new TextView(c);
        v.setText(text);
        v.setTextSize(22);
        v.setTypeface(medium());
        v.setTextColor(Fx.txt(c));
        return v;
    }

    // ---------------------------------------------------------------- incognito route

    /**
     * v1.4.14 — THE INCOGNITO RETURN ROUTE (the intent-leak fix).
     *
     * The satellite screens (bookmarks, history, saved pages, downloads,
     * settings…) run in the MAIN process even when they are opened from
     * the incognito browser — the manifest gives them no android:process,
     * and the process is a property of the ACTIVITY, not of who launched
     * it. Their row taps used to fire plain
     * {@code new Intent(this, BrowserActivity.class)} VIEW intents, so a
     * bookmark opened from the incognito side loaded in the NORMAL
     * browser: normal cookie jar, normal history, zero privacy — the
     * "sometimes spawns in the normal BrowserActivity" field report.
     *
     * The fix is a stamp-and-return contract, all through these two doors:
     *  - {@link #launchSatellite}: the launcher stamps the satellite's
     *    intent with EXTRA_FROM_INCOGNITO when it itself is the incognito
     *    process (TabManager.INCOGNITO — the per-process flag) or when it
     *    is a satellite that was itself stamped (Settings → Bookmarks
     *    chains keep the stamp);
     *  - {@link #browserOpenIntent}: a stamped satellite routes its URL
     *    opens to IncognitoActivity — the same ACTION_VIEW contract
     *    BrowserActivity answers, in the :incognito process with the
     *    private data dir — instead of BrowserActivity.class.
     *
     * New tabs created INSIDE a browser process never ride intents at all
     * (BrowserActivity.openNewTab's process law); the only intents here
     * are the satellite returns, and they now land on the right side.
     */
    public static final String EXTRA_FROM_INCOGNITO = "bolt_from_incognito";

    /** launch a satellite screen, carrying this side's privacy stamp. */
    public static void launchSatellite(Activity a, Class<?> cls) {
        try {
            Intent i = new Intent(a, cls);
            boolean inc = com.bolt.browser.core.TabManager.INCOGNITO
                    || (a.getIntent() != null
                        && a.getIntent().getBooleanExtra(EXTRA_FROM_INCOGNITO, false));
            if (inc) i.putExtra(EXTRA_FROM_INCOGNITO, true);
            a.startActivity(i);
            // v1.4.37-beta8 (P3): the global Motion tier owns the satellite
            // open transition (Fast/Slow override; Off snaps; Normal rides
            // the theme's 380ms pair)
            Motion.applyActivityOpen(a);
        } catch (Throwable ignored) {}
    }

    /** the VIEW intent that opens [url] — routed to the side the current
     *  screen was launched from (stamped satellites return to incognito). */
    public static Intent browserOpenIntent(Activity from, String url) {
        boolean inc = from.getIntent() != null
                && from.getIntent().getBooleanExtra(EXTRA_FROM_INCOGNITO, false);
        Intent i = new Intent(from, inc
                ? com.bolt.browser.ui.IncognitoActivity.class
                : com.bolt.browser.ui.BrowserActivity.class);
        i.setAction(Intent.ACTION_VIEW);
        i.setData(Uri.parse(url));
        return i;
    }

    // ---------------------------------------------------------------- buttons

    private static final int BTN_H = 48;

    /** filled accent button (pill, contrast-aware label, ripple) — a LIGHT
     *  accent (Mono paper) flips the label to near-black. */
    public static Button filled(Context c, String text) {
        Button b = new Button(c);
        b.setText(text);
        b.setAllCaps(false);
        b.setTextColor(Fx.onAccent(c));
        b.setTextSize(16);
        b.setTypeface(medium());
        b.setMinHeight(Fx.dp(c, BTN_H));
        b.setBackground(ripple(pill(Fx.accent(c))));
        b.setPadding(Fx.dp(c, 22), 0, Fx.dp(c, 22), 0);
        return b;
    }

    /** tonal button (soft accent fill, accent label) — the M3 secondary */
    public static Button tonal(Context c, String text) {
        Button b = new Button(c);
        b.setText(text);
        b.setAllCaps(false);
        b.setTextColor(Fx.accentText(c));
        b.setTextSize(16);
        b.setTypeface(medium());
        b.setMinHeight(Fx.dp(c, BTN_H));
        b.setBackground(ripple(pill(Fx.accentSoft(c))));
        b.setPadding(Fx.dp(c, 22), 0, Fx.dp(c, 22), 0);
        return b;
    }

    /** quiet button (surface fill, outline hairline, text label) */
    public static Button quiet(Context c, String text) {
        Button b = new Button(c);
        b.setText(text);
        b.setAllCaps(false);
        b.setTextColor(Fx.txt(c));
        b.setTextSize(16);
        b.setTypeface(medium());
        b.setMinHeight(Fx.dp(c, BTN_H));
        GradientDrawable g = pill(Fx.surface(c));
        g.setStroke(Math.max(1, Fx.dp(c, 1)), Fx.outline(c));
        b.setBackground(ripple(g));
        b.setPadding(Fx.dp(c, 22), 0, Fx.dp(c, 22), 0);
        return b;
    }

    private static GradientDrawable pill(int color) {
        GradientDrawable g = new GradientDrawable();
        g.setColor(color);
        g.setCornerRadius(999); // px — clamps to a full pill at control sizes
        return g;
    }

    private static RippleDrawable ripple(android.graphics.drawable.Drawable bg) {
        GradientDrawable mask = new GradientDrawable();
        mask.setCornerRadius(999);
        mask.setColor(0xFFFFFFFF);
        return new RippleDrawable(ColorStateList.valueOf(0x33888888), bg, mask);
    }

    // ---------------------------------------------------------------- bottom sheets

    /**
     * The modern sheet body: rounded 24dp top corners (skin-aware: glass gets
     * the translucent fill + hairline rim), a grab-handle pill at the top,
     * and padded column to add rows into. Returns the LinearLayout to fill.
     */
    // ---------------------------------------------------------------- v1.4.37-beta110 (P5.1) shared settings components

    /** v1.4.37-beta110 (P5.1) — THE SHARED SETTINGS-SHEET COMPONENTS (house
     *  style): one heading, one note, one 48 dp row, one badge. Settings
     *  sheets/screens build their rows with these so typography, spacing
     *  and tint stay identical across screens (no ad-hoc LinearLayout lists). */
    public static TextView sheetHeading(Context c, String text) {
        TextView t = new TextView(c);
        t.setText(text);
        t.setTextSize(18f);
        t.setTypeface(medium());
        t.setTextColor(Fx.txt(c));
        t.setPadding(Fx.dp(c, 4), Fx.dp(c, 12), Fx.dp(c, 4), Fx.dp(c, 8));
        return t;
    }

    /** v1.4.37-beta110 (P5.1) — the shared sheet note (13sp dim, 1.4 line rhythm). */
    public static TextView sheetNote(Context c, String text) {
        TextView t = new TextView(c);
        t.setText(text);
        t.setTextSize(13f);
        t.setTextColor(Fx.dim(c));
        t.setLineSpacing(Fx.dp(c, 2), 1f);
        t.setPadding(Fx.dp(c, 4), Fx.dp(c, 4), Fx.dp(c, 4), Fx.dp(c, 8));
        return t;
    }

    /** v1.4.37-beta110 (P5.1) — the shared 48 dp settings row (16 dp gutter rhythm). */
    public static LinearLayout sheetRow(Context c) {
        LinearLayout row = new LinearLayout(c);
        row.setOrientation(LinearLayout.HORIZONTAL);
        row.setGravity(Gravity.CENTER_VERTICAL);
        row.setMinimumHeight(Fx.dp(c, 48));
        row.setPadding(Fx.dp(c, 4), Fx.dp(c, 6), Fx.dp(c, 4), Fx.dp(c, 6));
        return row;
    }

    /** v1.4.37-beta112 (P2) — the shared MULTI-LINE settings block: a bare
     *  VERTICAL container for a row that needs more than one line (an
     *  engine card's label line over its action line). No styling of its
     *  own — the lines inside are sheetRows; this exists so no settings
     *  sheet ever builds a bespoke raw LinearLayout again (the beta110
     *  house-style law, extended by the beta112 voice-sheet fix: the
     *  weighted label must share a line with its buttons to starve). */
    public static LinearLayout sheetBlock(Context c) {
        LinearLayout block = new LinearLayout(c);
        block.setOrientation(LinearLayout.VERTICAL);
        return block;
    }

    /** v1.4.37-beta110 (P5.1) — the shared engine badge (Local / Online / 0 MB). */
    public static TextView badge(Context c, String text) {
        TextView b = new TextView(c);
        b.setText(text);
        b.setTextSize(11f);
        b.setTypeface(medium());
        b.setTextColor(Fx.accentText(c));
        b.setPadding(Fx.dp(c, 8), Fx.dp(c, 3), Fx.dp(c, 8), Fx.dp(c, 3));
        GradientDrawable g = new GradientDrawable();
        g.setCornerRadius(Fx.dp(c, 999));
        g.setColor(Fx.accentSoft(c));
        b.setBackground(g);
        return b;
    }

    public static LinearLayout sheetBody(Context c) {
        LinearLayout list = new LinearLayout(c);
        list.setOrientation(LinearLayout.VERTICAL);
        int ph = Fx.dp(c, 18);
        list.setPadding(ph, Fx.dp(c, 8), ph, ph);
        list.addView(grabHandle(c), new LinearLayout.LayoutParams(
                Fx.dp(c, 36), Fx.dp(c, 4), Gravity.CENTER_HORIZONTAL));
        return list;
    }

    private static View grabHandle(Context c) {
        View v = new View(c);
        GradientDrawable g = new GradientDrawable();
        g.setCornerRadius(Fx.dp(c, 2));
        // beta52 — the grab handle picks up the runtime accent
        g.setColor((Fx.accent(c) & 0x00FFFFFF) | 0x66000000);
        v.setBackground(g);
        return v;
    }

    /** skin-aware rounded-top sheet background (per-skin radius: sheets run
     *  a notch rounder than cards).
     *  v1.4.37-beta17 (P6) — THE SHEET HAIRLINE LAW: EVERY skin strokes the
     *  1px rim now (was: glass + shadow skins only) — every card, tile and
     *  row inside a sheet carries a hairline, so a hairless sheet read as
     *  an unfinished edge on the flat skins (Zen). The 24dp family radius
     *  (ZenTokens.RADIUS_SHEET_DP) pins the flat skins' sheet corner too. */
    public static GradientDrawable sheetBg(Context c) {
        GradientDrawable g = new GradientDrawable();
        int radiusDp = Fx.isGlass(c) || wantShadows(c)
                ? Math.min(28, Fx.radius(c) + 4)
                : com.bolt.browser.util.ZenTokens.RADIUS_SHEET_DP;
        int r = Fx.dp(c, radiusDp);
        g.setCornerRadii(new float[]{r, r, r, r, 0, 0, 0, 0});
        if (Fx.isGlass(c)) {
            boolean dark = Prefs.get(c).isDark();
            g.setColor(dark ? 0xF2141420 : 0xF2F7F8FC);
            g.setStroke(Math.max(1, Fx.dp(c, 1)), dark ? 0x29FFFFFF : 0x291B1B2E);
        } else {
            g.setColor(Fx.surface(c));
            g.setStroke(Math.max(1, Fx.dp(c, 1)),
                    wantShadows(c) ? Fx.outline(c)
                            : com.bolt.browser.util.ZenTokens.hairline(c));
        }
        return g;
    }

    /**
     * Wrap a sheet body in a bottom-anchored Dialog and show it. Keeps the
     * v1.3.33 mechanics (transparent window + bottom gravity + dim) that
     * make the glass fill read as real glass.
     */
    public static Dialog showSheet(Activity a, LinearLayout body) {
        ScrollView sc = new ScrollView(a);
        sc.addView(body);
        sc.setOverScrollMode(View.OVER_SCROLL_NEVER);
        return showSheetView(a, sc);
    }

    /**
     * v1.4.37-beta9 (T3) — THE SWIPE-DISMISS CONTAINER (Gemini's round §3):
     * the transparent frame every zen sheet rides. Top-of-scroll
     * drag-to-dismiss, the Chrome/Material sheet law:
     *  - a downward drag (dy &gt; touchSlop) is intercepted ONLY when the
     *    sheet's scrollable child was at its very top at ACTION_DOWN
     *    (!canScrollVertically(-1)) — a scrolled sheet keeps its scroll;
     *    the grab handle + title live INSIDE the scrollable, so a visible
     *    handle means at-top by construction;
     *  - while dragging, the sheet translates with the finger
     *    (translationY = max(0, dy)) and the backdrop scrim dims
     *    proportionally (0.55 -> 0);
     *  - on release: past ~28% of the sheet height OR a fast downward
     *    fling dismisses (the exit slide is Motion-scaled); anything else
     *    springs back to 0f (Motion-scaled, the morph family's own
     *    PathInterpolator) with the scrim re-dimming.
     * The Off tier snaps: instant dismiss, instant settle.
     *
     * v1.4.37-beta12 (P4) — THE FLICKER FIX (the maintainer's field ask:
     * "the scrollable to close menus don't close smoothly when scrolling
     * slowly to close, like if I hold my finger at some point while
     * scrolling, the menu list flickers between two positions near my
     * finger repeatedly"). THE CORPSE: the drag tracked LOCAL getY() and
     * wrote it into translationY — but local Y shifts with this view's
     * OWN translation, so every event solved T_new = D − T_prev: a
     * PERIOD-2 OSCILLATION (0 → D → 0 → D…, one flip per incoming MOVE
     * — exactly the "flickers between two positions repeatedly" the
     * maintainer saw; a fast flick only LOOKED smooth because both
     * alternating positions were "down").
     * THE FIX — THE RAW-COORDINATES LAW: the drag delta reads RAW Y
     * (immune to this view's own translation — 1:1 finger tracking, the
     * true Material feel); the sheet REBASES to the arm point so the
     * consumed slop never jumps it; and the interception demands a
     * DOMINANT DOWNWARD axis (dy &gt; slop AND dy &gt; |dx|) so a
     * horizontal page scroll (the quick settings matrix) can never arm
     * the dismiss mid-swipe.
     *
     * v1.4.37-beta13 (P4) — THE FAST-SCROLL FIX (the maintainer's field
     * report: "sometimes fast scroll down does not close the menu
     * always"). THE CORPSE: the at-top gate was snapshotted at DOWN on
     * the DIRECT child only — a gesture that started MID-LIST (content
     * under the finger could still scroll up at DOWN) could never arm
     * the dismiss, no matter how hard the finger later flicked down
     * after the list hit its top; the group sheet's member list rides a
     * LinearLayout inside this container, so the snapshot read the
     * BODY, never the list under the finger. THE LIVE-CONTENT LAW: the
     * gate now walks the DESCENDANT under the finger on EVERY move —
     * any view along the touched path that can still scroll up keeps
     * the gesture for itself, and the moment that content reaches its
     * top while the finger keeps moving down, the drag arms: a fast
     * scroll down closes EVERY time, from the top or from mid-list.
     * The full-gesture velocity ride (every event, intercept included)
     * makes the fling verdict measure the WHOLE gesture, not the tail
     * after the arm.
     */
    public static class SwipeDismissLayout extends FrameLayout {
        private final int slop;
        private android.app.Dialog dialog;
        private float downY, downRawX, downRawY;
        private boolean dragging;
        private android.view.VelocityTracker vt;

        public SwipeDismissLayout(Context c) {
            super(c);
            // v1.4.37-beta83 (P0) — the press-observer clobber law: the
            // swipe-dismiss gesture owns this frame; PressFx must never
            // replace its handling on any attachTree walk
            PressFx.reserve(this);
            slop = android.view.ViewConfiguration.get(c).getScaledTouchSlop();
        }

        /** the owning dialog (for the scrim dim + the dismiss). */
        public void bind(android.app.Dialog d) { dialog = d; }

        /**
         * v1.4.37-beta13 (P4) — THE LIVE-CONTENT LAW: true when ANY view
         * along the touched path (this container or a descendant under
         * the finger) can still scroll up. While true, that content owns
         * the gesture — the dismiss drag may only arm once everything
         * under the finger sits at its top, checked LIVE on every move
         * so a list that STARTED mid-scroll still hands the gesture over
         * the moment its top arrives (the fast-scroll corpse).
         */
        private boolean contentUnderCanScrollUp(float x, float y) {
            return childScrollsUp(this, x, y);
        }

        private boolean childScrollsUp(ViewGroup g, float x, float y) {
            for (int i = g.getChildCount() - 1; i >= 0; i--) {
                View c = g.getChildAt(i);
                if (c.getVisibility() != View.VISIBLE) continue;
                if (x < c.getLeft() || x > c.getRight()
                        || y < c.getTop() || y > c.getBottom()) continue;
                if (c.canScrollVertically(-1)) return true;
                if (c instanceof ViewGroup
                        && childScrollsUp((ViewGroup) c, x - c.getLeft(), y - c.getTop()))
                    return true;
            }
            return false;
        }

        /** the dominant-downward test (the raw-coordinate form). */
        private boolean downwardIntent(android.view.MotionEvent ev) {
            float dy = ev.getRawY() - downRawY;
            return dy > slop && dy > Math.abs(ev.getRawX() - downRawX);
        }

        private void dimFor(float dy) {
            try {
                if (dialog == null || dialog.getWindow() == null || getHeight() <= 0) return;
                float frac = Math.min(1f, dy / (getHeight() * 0.62f));
                dialog.getWindow().setDimAmount(0.55f * (1f - frac));
            } catch (Throwable ignored) {}
        }

        private void restoreDim() {
            try {
                if (dialog != null && dialog.getWindow() != null)
                    dialog.getWindow().setDimAmount(0.55f);
            } catch (Throwable ignored) {}
        }

        @Override
        public boolean onInterceptTouchEvent(android.view.MotionEvent ev) {
            // the full-gesture velocity ride (beta13 P4): events seen
            // BEFORE the interception feed the tracker too, so a fling that
            // armed late (a mid-list scroll that just hit the top) still
            // measures its WHOLE speed at release
            if (vt != null) try { vt.addMovement(ev); } catch (Throwable ignored) {}
            switch (ev.getActionMasked()) {
                case android.view.MotionEvent.ACTION_DOWN:
                    downY = ev.getY();
                    downRawX = ev.getRawX();
                    downRawY = ev.getRawY();
                    dragging = false;
                    if (vt != null) vt.recycle();
                    vt = android.view.VelocityTracker.obtain();
                    vt.addMovement(ev);
                    break;
                case android.view.MotionEvent.ACTION_MOVE:
                    // THE LIVE-CONTENT LAW: arm only when nothing under the
                    // finger can still scroll up AND the intent is
                    // dominantly downward — a scroll that started mid-list
                    // hands the gesture over the moment its top arrives
                    if (!dragging && !contentUnderCanScrollUp(ev.getX(), ev.getY())
                            && downwardIntent(ev)) {
                        dragging = true;
                        // REBASE at the arm point: the sheet starts moving
                        // from where it IS (the consumed slop never jumps)
                        downRawY = ev.getRawY();
                        downRawX = ev.getRawX();
                        animate().cancel();
                        return true;   // the sheet follows the finger now
                    }
                    break;
            }
            return false;
        }

        @Override
        public boolean onTouchEvent(android.view.MotionEvent ev) {
            if (vt != null) try { vt.addMovement(ev); } catch (Throwable ignored) {}
            switch (ev.getActionMasked()) {
                case android.view.MotionEvent.ACTION_DOWN:
                    downY = ev.getY();
                    downRawX = ev.getRawX();
                    downRawY = ev.getRawY();
                    return true;
                case android.view.MotionEvent.ACTION_MOVE:
                    if (!dragging && !contentUnderCanScrollUp(ev.getX(), ev.getY())
                            && downwardIntent(ev)) {
                        dragging = true;
                        downRawY = ev.getRawY();   // the rebase (no slop jump)
                        downRawX = ev.getRawX();
                        animate().cancel();
                    }
                    if (dragging) {
                        // THE RAW-COORDINATES LAW: translationY = the RAW
                        // delta — local getY() moves with this view's own
                        // translation and fed the period-2 oscillation
                        setTranslationY(Math.max(0f, ev.getRawY() - downRawY));
                        dimFor(getTranslationY());
                    }
                    return true;
                case android.view.MotionEvent.ACTION_UP:
                case android.view.MotionEvent.ACTION_CANCEL:
                    if (!dragging) return false;
                    dragging = false;
                    float vy = 0f;
                    try {
                        if (vt != null) {
                            vt.computeCurrentVelocity(1000);
                            vy = vt.getYVelocity();
                        }
                    } catch (Throwable ignored) {}
                    if (vt != null) { vt.recycle(); vt = null; }
                    float dy = getTranslationY();
                    // v1.4.37-beta14 (P5) — THE SOONER-COMMIT LAW (the
                    // maintainer's ask: "the scroll down to close still
                    // needs a bit too long drag down to start closing"):
                    // the release verdict fired at 18% of the sheet
                    // (was 28%) and the fling door read 1600px/s (was
                    // 2000).
                    // v1.4.37-beta18 (P4) — THE EASIER-CLOSE LAW (the
                    // maintainer's field report: "the scroll down to
                    // close the menus still require too much of a swipe
                    // down to actually close. Make it close easier"):
                    // the verdict fires at 10% of the sheet — a ~45dp
                    // drag on a standard sheet — and the fling door reads
                    // 1200px/s (a lazy flick). The settle-back keeps the
                    // rest; the arm law (top-of-scroll + dominant-down)
                    // is untouched, so a scroll never mis-closes.
                    boolean past = getHeight() > 0 && dy > getHeight() * 0.10f;
                    boolean flingDown = vy > 1200f;
                    if (past || flingDown) dismissDragged();
                    else settleBack();
                    return true;
            }
            return false;
        }

        /** the dragged exit — v1.4.37-beta19 (P1): THE TRANSITION FAMILY
         *  routes this door (the maintainer's ask: the snap disintegrate
         *  close + the picker in Appearance). Slide keeps today's rest-of-
         *  the-way slide, Fade fades, Snap disintegrates from the exact
         *  dragged position; all Motion-scaled (Off snaps). */
        private void dismissDragged() {
            try {
                TransitionFx.dismissDragged(dialog, this);
            } catch (Throwable ignored) {
                try { if (dialog != null) dialog.dismiss(); } catch (Throwable ignored2) {}
            }
        }

        /** the settle-back: spring to 0f + re-dim the scrim, Motion-scaled
         *  (the morph family's own curve; Off snaps instantly). */
        private void settleBack() {
            try {
                long ms = Motion.ms(getContext(), 240L);
                if (ms <= 0L) {
                    setTranslationY(0f);
                    restoreDim();
                    return;
                }
                animate().cancel();
                animate()
                        .translationY(0f)
                        .setDuration(ms)
                        .setInterpolator(new android.view.animation
                                .PathInterpolator(0.2f, 0.9f, 0.2f, 1f))
                        .withEndAction(this::restoreDim)
                        .start();
            } catch (Throwable ignored) {
                setTranslationY(0f);
                restoreDim();
            }
        }

        @Override
        protected void onDetachedFromWindow() {
            if (vt != null) { try { vt.recycle(); } catch (Throwable ignored) {} vt = null; }
            super.onDetachedFromWindow();
        }
    }

    /**
     * v1.4.14 — the RECYCLER sheet door. showSheet() wraps every body in a
     * ScrollView, which is right for static row stacks but WRONG for a
     * RecyclerView: nested scrolling steals the vertical touch stream and
     * an ItemTouchHelper drag inside can never run. This variant takes the
     * content as the dialog's ROOT directly (no ScrollView wrapper) — the
     * caller's RecyclerView owns scrolling AND dragging. Same window
     * mechanics, same night veil, same rounded sheet background.
     * v1.4.37-beta9 (T3): the content now rides the SwipeDismissLayout —
     * every sheet door (this one included) owns the drag-to-dismiss law.
     */
    public static Dialog showSheetView(Activity a, View content) {
        content.setBackground(sheetBg(a));
        SwipeDismissLayout wrap = new SwipeDismissLayout(a);
        wrap.addView(content, new FrameLayout.LayoutParams(-1, -2));
        Dialog d = new Dialog(a);
        d.setContentView(wrap);
        wrap.bind(d);
        Window w = d.getWindow();
        if (w != null) {
            w.setBackgroundDrawable(new android.graphics.drawable.ColorDrawable(Color.TRANSPARENT));
            w.setLayout(-1, -2);
            w.setGravity(Gravity.BOTTOM);
        }
        d.show();
        morphSheet(d, wrap);
        // v1.3.48 — the night veil covers open dialogs too (a veil on the
        // activity window cannot tint a separate dialog window; the sheet
        // tints itself). All sheets go through here.
        try { com.bolt.browser.util.NightScreen.attachDialog(d); } catch (Throwable ignored) {}
        return d;
    }

    /**
     * v1.4.37-beta12 (P3) — THE RISE SHEET DOOR (the maintainer's ask:
     * "make the quick settings slide from down to up instead of up to
     * down"). THE CORPSE this door buries: showSheetView laid the window
     * out WRAP_CONTENT first, and a weighted grid child under a wrap
     * window grabs the WHOLE available height in LinearLayout's second
     * measure pass — the sheet first laid out near FULL-SCREEN, then the
     * caller's post-layout cap cut the window to half and the sheet's
     * TOP EDGE visibly DROPPED to the middle (the user reads exactly
     * that as "slides from up to down").
     *
     * THE FIX, TWO LAWS:
     *  1. THE PRE-SIZED WINDOW — the caller knows the height it wants;
     *     the window is laid out EXACTLY [heightPx] BEFORE show() (the
     *     weighted body derives its share inside the fixed window; the
     *     top edge never moves).
     *  2. THE RISE — the sheet starts fully below the screen edge and
     *     slides UP into place (the true bottom-sheet entrance; Motion-
     *     scaled on the morph family's own PathInterpolator; the Off
     *     tier lands instantly), the scrim fading in with it. The
     *     dismissal keeps the SwipeDismissLayout door (the T3 law).
     */
    public static Dialog showSheetRise(Activity a, View content, int heightPx) {
        content.setBackground(sheetBg(a));
        SwipeDismissLayout wrap = new SwipeDismissLayout(a);
        wrap.addView(content, new FrameLayout.LayoutParams(-1, -1));
        Dialog d = new Dialog(a);
        d.setContentView(wrap);
        d.setCanceledOnTouchOutside(true);   // one more dismissal door
        wrap.bind(d);
        int h = Math.max(heightPx, Fx.dp(a, 320));
        Window w = d.getWindow();
        if (w != null) {
            w.setBackgroundDrawable(new android.graphics.drawable.ColorDrawable(Color.TRANSPARENT));
            w.setLayout(-1, h);              // the PRE-SIZED window (law 1)
            w.setGravity(Gravity.BOTTOM);
            w.setDimAmount(0.18f);
        }
        d.show();
        long ms = Motion.ms(a, 360L);
        if (ms <= 0L) {
            if (w != null) w.setDimAmount(0.55f);
            wrap.setTranslationY(0f);
            wrap.setAlpha(1f);
        } else {
            // THE RISE (law 2): fully below the edge, then up
            wrap.setTranslationY(h);
            wrap.animate().translationY(0f)
                    .setDuration(ms)
                    .setInterpolator(new android.view.animation.PathInterpolator(
                            0.2f, 0.9f, 0.2f, 1f))
                    .start();
            try {
                final Window fw = w;
                ValueAnimator dim = ValueAnimator.ofFloat(0.18f, 0.55f);
                dim.setDuration(ms);
                dim.addUpdateListener(an -> {
                    try { fw.setDimAmount((Float) an.getAnimatedValue()); }
                    catch (Throwable ignored) {}
                });
                dim.start();
            } catch (Throwable ignored) {}
        }
        try { com.bolt.browser.util.NightScreen.attachDialog(d); } catch (Throwable ignored) {}
        return d;
    }

    /** v1.4.37-beta7 (P6) / v1.4.37-beta8 (P3) — THE SHEET MORPH: every
     *  zen sheet enters sliding up on the PathInterpolator(0.2, 0.9, 0.2, 1)
     *  — a 340ms base scaled by the global Animation-speed tier (Motion) —
     *  with the backdrop scrim set to the 0.55 law (the window dim).
     *  Applies to ANY sheet dialog + its content (the shared door used by
     *  showSheetView AND BrowserActivity's own sheet renderer); the Off
     *  tier lands the sheet directly with NO animation. The dismiss keeps
     *  the dialog's own quick fade (the spring exit rides
     *  springDismissSheet where callers own it). */
    public static void morphSheet(Dialog d, View content) {
        try {
            Window w = d != null ? d.getWindow() : null;
            if (w != null) w.setDimAmount(0.55f);
            long ms = Motion.ms(content.getContext(), 400L);
            if (ms <= 0L) {          // the Off tier: instant
                content.setTranslationY(0f);
                content.setAlpha(1f);
                return;
            }
            content.setTranslationY(Fx.dp(content.getContext(), 28));
            content.setAlpha(0f);
            content.animate().translationY(0f).alpha(1f)
                    .setDuration(ms)
                    .setInterpolator(new android.view.animation.PathInterpolator(
                            0.2f, 0.9f, 0.2f, 1f))
                    .start();
        } catch (Throwable ignored) { }
    }

    /** the sheet background with a 24 dp corner FLOOR (v1.4.37 wip5 P5 —
     *  the themed link sheet's ask; the shared sheetBg keeps the skin's
     *  own radius law — this floor never SHARPENS a skin, it only rounds
     *  a sharp one up to the floor for this sheet). */
    public static GradientDrawable sheetBgFloor(Context c, int floorDp) {
        GradientDrawable g = sheetBg(c);
        int r = Math.max(Fx.dp(c, floorDp), Fx.dp(c, Math.min(28, Fx.radius(c) + 4)));
        g.setCornerRadii(new float[]{r, r, r, r, 0, 0, 0, 0});
        return g;
    }

    /**
     * v1.4.37 wip5 (P5) — THE SPRING-ANIMATED SHEET (springAnimatedSheet):
     * the themed bottom sheet's enter/exit. The ENTER rides a springy
     * overshoot (scale 0.9 -> 1 with OvershootInterpolator + the alpha
     * ramp — the spring feel without a new dependency: the size law
     * forbids androidx.dynamicanimation for one animation); the EXIT
     * fades + slides the sheet down 140 ms before the dialog dismisses.
     * The 24 dp corner floor rides (sheetBgFloor). Same window mechanics,
     * same night veil, same dismissal contract as showSheetView.
     */
    public static Dialog springAnimatedSheet(Activity a, LinearLayout body) {
        body.setBackground(sheetBgFloor(a, 24));
        Dialog d = new Dialog(a);
        d.setContentView(body);
        Window w = d.getWindow();
        if (w != null) {
            w.setBackgroundDrawable(new android.graphics.drawable.ColorDrawable(Color.TRANSPARENT));
            w.setLayout(-1, -2);
            w.setGravity(Gravity.BOTTOM);
        }
        // the ENTER spring (runs after the window attaches) — the Motion
        // tier scales it (v1.4.37-beta8 P3: base 340ms; Off lands directly)
        try {
            long ms = Motion.ms(a, 400L);
            if (ms <= 0L) {
                body.setAlpha(1f);
                body.setScaleX(1f);
                body.setScaleY(1f);
            } else {
                body.setAlpha(0f);
                body.setScaleX(0.9f);
                body.setScaleY(0.9f);
                body.setPivotY(body.getHeight() > 0 ? body.getHeight() : 1f);
                d.setOnShowListener(dd -> {
                    try {
                        body.animate().alpha(1f).scaleX(1f).scaleY(1f)
                                .setDuration(ms)
                                .setInterpolator(new android.view.animation
                                        .OvershootInterpolator(1.1f))
                                .start();
                    } catch (Throwable ignored) {}
                });
            }
        } catch (Throwable ignored) {}
        d.show();
        try { com.bolt.browser.util.NightScreen.attachDialog(d); } catch (Throwable ignored) {}
        // the EXIT: animateOutSheet + dismiss (the spring slides the sheet
        // down under the screen edge)
        return d;
    }

    /** v1.4.37 wip5 (P5) / beta8 (P3) — the spring EXIT: fade + slide
     *  down (a 260ms base scaled by the Motion tier), then dismiss. The
     *  Off tier dismisses instantly. Safe on any showing dialog. */
    public static void springDismissSheet(Dialog d) {
        try {
            if (d == null || !d.isShowing()) return;
            View c = d.getWindow() != null
                    ? d.getWindow().getDecorView() : null;
            if (c == null) { d.dismiss(); return; }
            long ms = Motion.ms(c.getContext(), 320L);
            if (ms <= 0L) { d.dismiss(); return; }
            c.animate().alpha(0f).translationY(c.getHeight() / 4f)
                    .setDuration(ms)
                    .setInterpolator(new android.view.animation
                            .AccelerateInterpolator(1.4f))
                    .withEndAction(() -> {
                        try { d.dismiss(); } catch (Throwable ignored) {}
                    }).start();
        } catch (Throwable ignored) {
            try { d.dismiss(); } catch (Throwable ignored2) {}
        }
    }

    // ---------------------------------------------------------------- choice sheet

    /** callback for choiceSheet */
    public interface Pick { void pick(int index); }

    /** v1.4.37-beta8 (P6) — the confirm ask as a ZEN choice sheet (the
     *  stock AlertDialog retire law): [title] over Yes/[no]-style rows. */
    public static void askSheet(final Activity a, String title,
            String yes, String no, final Runnable onYes) {
        choiceSheet(a, title, new String[]{yes, no}, 0, ix -> {
            if (ix == 0 && onYes != null) onYes.run();
        });
    }

    /** callback for inputSheet */
    public interface Input { void done(String text); }

    /** v1.4.37-beta8 (P6) — THE NOTICE SHEET: an informational message with
     *  ONE filled action (the stock message-AlertDialog retire law); a tap
     *  outside dismisses without acting. */
    public static android.app.Dialog noticeSheet(final Activity a, String title,
            String message, String actionLabel, final Runnable onAction) {
        LinearLayout body = sheetBody(a);
        TextView t = new TextView(a);
        t.setText(title);
        t.setTextSize(18);
        t.setTypeface(medium());
        t.setTextColor(Fx.txt(a));
        t.setPadding(Fx.dp(a, 4), Fx.dp(a, 12), Fx.dp(a, 4), Fx.dp(a, 4));
        body.addView(t, new LinearLayout.LayoutParams(-1, -2));
        TextView m = new TextView(a);
        m.setText(message);
        m.setTextSize(14);
        m.setTextColor(Fx.dim(a));
        m.setLineSpacing(Fx.dp(a, 2), 1f);
        m.setPadding(Fx.dp(a, 4), 0, Fx.dp(a, 4), Fx.dp(a, 4));
        body.addView(m, new LinearLayout.LayoutParams(-1, -2));
        final android.app.Dialog[] dRef = new android.app.Dialog[1];
        if (actionLabel != null) {
            Button act = filled(a, actionLabel);
            act.setOnClickListener(v -> {
                tap(v);
                try { TransitionFx.dismissSheet(dRef[0]); } catch (Throwable ignored) {}
                if (onAction != null) {
                    try { onAction.run(); } catch (Throwable ignored) {}
                }
            });
            LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(-1, Fx.dp(a, 48));
            lp.topMargin = Fx.dp(a, 12);
            body.addView(act, lp);
        }
        // v1.4.37-beta83 (P0) — the universal press restore: every row/
        // button in this body gets the observe-only press observer (the
        // clobber law: this body's rows carry NO touch listeners — the
        // press-owned builders never route through here)
        PressFx.attachTree(body);
        dRef[0] = showSheet(a, body);
        return dRef[0];
    }

    /** the form sheet's save contract: run the save; false = validation
     *  failed (toast first) and the sheet STAYS OPEN with the fields. */
    public interface FormSave { boolean save(); }

    /** v1.4.37-beta8 (P6) — THE MULTI-FIELD FORM SHEET (the stock
     *  AlertDialog retire law): a ZEN bottom sheet carrying [fields] (the
     *  caller pre-builds its EditTexts/rows — presets and hints included)
     *  under a title, with one filled action button. The button dismisses
     *  ONLY when [onSave] returns true — a validation failure (false, with
     *  the caller's toast) keeps the form + the typed input, exactly like
     *  the stock dialogs it retires. */
    public static android.app.Dialog showFormSheet(final Activity a, String title,
            java.util.List<android.view.View> fields, String actionLabel,
            final FormSave onSave) {
        LinearLayout body = sheetBody(a);
        TextView t = new TextView(a);
        t.setText(title);
        t.setTextSize(18);
        t.setTypeface(medium());
        t.setTextColor(Fx.txt(a));
        t.setPadding(Fx.dp(a, 4), Fx.dp(a, 12), Fx.dp(a, 4), Fx.dp(a, 8));
        body.addView(t, new LinearLayout.LayoutParams(-1, -2));
        for (android.view.View f : fields) {
            if (f == null) continue;
            try {
                if (f instanceof EditText) {
                    ((EditText) f).setBackground(com.bolt.browser.util.ZenTokens.pillBg(a));
                    int ph = Fx.dp(a, 16), pv = Fx.dp(a, 12);
                    f.setPadding(ph, pv, ph, pv);
                }
            } catch (Throwable ignored) {}
            LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(-1, -2);
            lp.topMargin = Fx.dp(a, 8);
            body.addView(f, lp);
        }
        final android.app.Dialog[] dRef = new android.app.Dialog[1];
        Button ok = filled(a, actionLabel);
        ok.setOnClickListener(v -> {
            tap(v);
            if (onSave == null || onSave.save()) {
                try { TransitionFx.dismissSheet(dRef[0]); } catch (Throwable ignored) {}
            }
        });
        LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(-1, Fx.dp(a, 48));
        lp.topMargin = Fx.dp(a, 14);
        body.addView(ok, lp);
        // v1.4.37-beta83 (P0) — the universal press restore
        PressFx.attachTree(body);
        dRef[0] = showSheet(a, body);
        return dRef[0];
    }

    /** v1.4.37-beta8 (P6) — the single-field form as a ZEN bottom sheet
     *  (the stock AlertDialog retire law): a pill EditText + the filled
     *  action button; the sheet stays open ONLY on validation retry (the
     *  caller toasts + returns false). */
    public static interface InputValidator { boolean ok(String text); }

    public static android.app.Dialog inputSheet(final Activity a, String title,
            String hint, String preset, String actionLabel, final Input onDone) {
        LinearLayout body = sheetBody(a);
        TextView t = new TextView(a);
        t.setText(title);
        t.setTextSize(18);
        t.setTypeface(medium());
        t.setTextColor(Fx.txt(a));
        t.setPadding(Fx.dp(a, 4), Fx.dp(a, 12), Fx.dp(a, 4), Fx.dp(a, 8));
        body.addView(t, new LinearLayout.LayoutParams(-1, -2));
        final EditText et = new EditText(a);
        et.setHint(hint);
        et.setSingleLine(true);
        et.setText(preset == null ? "" : preset);
        if (preset != null && !preset.isEmpty()) et.setSelection(et.getText().length());
        et.setBackground(com.bolt.browser.util.ZenTokens.pillBg(a));
        et.setPadding(Fx.dp(a, 16), Fx.dp(a, 12), Fx.dp(a, 16), Fx.dp(a, 12));
        body.addView(et, new LinearLayout.LayoutParams(-1, -2));
        final android.app.Dialog[] dRef = new android.app.Dialog[1];
        Button ok = filled(a, actionLabel);
        ok.setOnClickListener(v -> {
            tap(v);
            final String val = et.getText().toString();
            try { TransitionFx.dismissSheet(dRef[0]); } catch (Throwable ignored) {}
            if (onDone != null) onDone.done(val);
        });
        LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(-1, Fx.dp(a, 48));
        lp.topMargin = Fx.dp(a, 14);
        body.addView(ok, lp);
        // v1.4.37-beta83 (P0) — the universal press restore
        PressFx.attachTree(body);
        dRef[0] = showSheet(a, body);
        return dRef[0];
    }

    /**
     * v1.3.35 — the tab-card "open" animation: newly inserted cards scale
     * 0.86→1 with a fade instead of DefaultItemAnimator's plain fade (the
     * "animated tab-card open/close" item). Removals/moves keep the default
     * behavior so the collapse stays buttery.
     * NOTE: the override point is the public animateAdd(ViewHolder) —
     * DefaultItemAnimator's own animateAddImpl is package-private (a
     * different package cannot override it).
     */
    public static class PopAnimator extends androidx.recyclerview.widget.DefaultItemAnimator {
        @Override
        public boolean animateAdd(
                final androidx.recyclerview.widget.RecyclerView.ViewHolder holder) {
            try {
                final View v = holder.itemView;
                // v1.4.37-beta8 (P3): the Motion tier owns the pop-in (the
                // Off tier lands the card directly — a recycled card never
                // depends on its entrance)
                long m = Motion.ms(v.getContext(), 260L);
                if (m <= 0L) {
                    v.setAlpha(1f);
                    v.setScaleX(1f);
                    v.setScaleY(1f);
                    dispatchAddFinished(holder);
                    return true;
                }
                v.setAlpha(0f);
                v.setScaleX(0.86f);
                v.setScaleY(0.86f);
                v.animate().alpha(1f).scaleX(1f).scaleY(1f)
                        .setDuration(m)
                        .setInterpolator(new android.view.animation.DecelerateInterpolator(1.6f))
                        .setListener(new android.animation.Animator.AnimatorListener() {
                            @Override public void onAnimationStart(android.animation.Animator a) {}
                            @Override public void onAnimationRepeat(android.animation.Animator a) {}
                            @Override public void onAnimationCancel(android.animation.Animator a) {
                                v.setAlpha(1f); v.setScaleX(1f); v.setScaleY(1f);
                                dispatchAddFinished(holder);
                            }
                            @Override public void onAnimationEnd(android.animation.Animator a) {
                                v.setAlpha(1f); v.setScaleX(1f); v.setScaleY(1f);
                                dispatchAddFinished(holder);
                            }
                        }).start();
            } catch (Throwable ignored) {
                dispatchAddFinished(holder);
            }
            return true;   // we own the animation
        }
    }

    /**
     * The modern replacement for AlertDialog.setSingleChoiceItems: a bottom
     * sheet with a grab handle, title, and radio rows (accent dot indicator,
     * 52dp touch targets). Dismisses on pick.
     */
    public static void choiceSheet(final Activity a, String title, String[] options,
            int selected, final Pick onPick) {
        choiceSheetIcons(a, title, options, null, selected, onPick);
    }

    /**
     * v1.4.23 — THE ICON-ROW SHEET: choiceSheet with a per-row drawable (an
     * int res id, 0 = no icon). Built for the engine picker: every row binds
     * its engine's official 64x64 raster mark (drawable-nodpi PNG — fixed
     * pixels on every device) beside the name; a 0 icon renders the plain
     * text row exactly as before. Brand marks are NEVER tinted — a row that
     * wants the theme tint passes its own tinted drawable. Rows stay
     * 52dp/52dp touch targets and dismiss on pick, same as the text sheet.
     */
    public static void choiceSheetIcons(final Activity a, String title, String[] options,
            int[] icons, int selected, final Pick onPick) {
        LinearLayout body = sheetBody(a);
        TextView t = new TextView(a);
        t.setText(title);
        t.setTextSize(18);
        t.setTypeface(medium());
        t.setTextColor(Fx.txt(a));
        t.setPadding(Fx.dp(a, 4), Fx.dp(a, 12), Fx.dp(a, 4), Fx.dp(a, 6));
        body.addView(t, new LinearLayout.LayoutParams(-1, -2));
        // captured dialog holder: assigned by showSheet AFTER the rows are
        // built, so the row listeners reach it through a final array
        final Dialog[] dRef = new Dialog[1];
        for (int i = 0; i < options.length; i++) {
            final int idx = i;
            LinearLayout row = new LinearLayout(a);
            row.setOrientation(LinearLayout.HORIZONTAL);
            row.setGravity(Gravity.CENTER_VERTICAL);
            row.setMinimumHeight(Fx.dp(a, 52));
            int ph = Fx.dp(a, 12), pv = Fx.dp(a, 8);
            row.setPadding(ph, pv, ph, pv);
            row.setBackground(a.getDrawable(R.drawable.bg_item));
            // v1.4.23 — the row's mark: a 22dp slot, brand colors as baked
            // (never tinted); rows without a drawable (0 / null) skip the
            // slot so the text sheet's geometry is unchanged
            if (icons != null && i < icons.length && icons[i] != 0) {
                try {
                    ImageView iv = new ImageView(a);
                    iv.setImageResource(icons[i]);
                    LinearLayout.LayoutParams ilp = new LinearLayout.LayoutParams(
                            Fx.dp(a, 22), Fx.dp(a, 22));
                    ilp.rightMargin = Fx.dp(a, 12);
                    row.addView(iv, ilp);
                } catch (Throwable ignored) {}
            }
            TextView label = new TextView(a);
            label.setText(options[i]);
            // v1.4.37-beta17 (P6): 15sp — the row family's number (the
            // actionSheet rows ride 15; the choice rows read one rung
            // hot beside their sibling sheet)
            label.setTextSize(15);
            label.setTextColor(Fx.txt(a));
            row.addView(label, new LinearLayout.LayoutParams(0, -2, 1f));
            row.addView(radioDot(a, i == selected), new LinearLayout.LayoutParams(-2, -2));
            row.setOnClickListener(v -> {
                tap(v);                                  // v1.3.36: haptic on pick
                try { TransitionFx.dismissSheet(dRef[0]); } catch (Throwable ignored) {}
                onPick.pick(idx);
            });
            body.addView(row, new LinearLayout.LayoutParams(-1, -2));
        }
        // v1.4.37-beta83 (P0) — the universal press restore (the choice
        // rows carry no touch listener of their own — safe to observe)
        PressFx.attachTree(body);
        dRef[0] = showSheet(a, body);
    }

    /** M3 radio: 20dp ring + 10dp inner dot when selected */
    private static FrameLayout radioDot(Context c, boolean on) {
        int size = Fx.dp(c, 20);
        FrameLayout fl = new FrameLayout(c);
        GradientDrawable ring = new GradientDrawable();
        ring.setShape(GradientDrawable.OVAL);
        ring.setStroke(Fx.dp(c, 2), on ? Fx.accent(c) : Fx.dim(c));
        fl.setBackground(ring);
        if (on) {
            View dot = new View(c);
            GradientDrawable g = new GradientDrawable();
            g.setShape(GradientDrawable.OVAL);
            g.setColor(Fx.accent(c));
            dot.setBackground(g);
            int d = Fx.dp(c, 10), off = (size - d) / 2;
            FrameLayout.LayoutParams lp = new FrameLayout.LayoutParams(d, d);
            lp.leftMargin = off;
            lp.topMargin = off;
            fl.addView(dot, lp);
        }
        fl.setLayoutParams(new ViewGroup.LayoutParams(size, size));
        return fl;
    }

    // ------------------------------------------------- v1.4.37-beta11 (P3) the compact colour family

    /**
     * v1.4.37-beta11 (P3) — ONE COLOUR DOT (24dp), the shared recipe for
     *  every colour picker surface (the group 3-dot's Color row, the
     *  create-group sheet): the ACTIVE dot wears a thin white ring, a
     *  2dp inner gap and the full fill; INACTIVE sits at 45% alpha with
     *  the hairline ring. Eight dots ride one line at 24dp + 10dp gaps
     *  = 262dp — a quarter of the thick text list it replaces.
     */
    public static FrameLayout colorDot(Context c, int color, boolean active) {
        FrameLayout fl = new FrameLayout(c);
        GradientDrawable ring = new GradientDrawable();
        ring.setShape(GradientDrawable.OVAL);
        if (active) {
            ring.setStroke(Math.max(2, Fx.dp(c, 2)), 0xFFFFFFFF);
        } else {
            ring.setStroke(Math.max(1, Fx.dp(c, 1)), ZenTokens.hairline(c));
        }
        fl.setBackground(ring);
        View fill = new View(c);
        GradientDrawable g = new GradientDrawable();
        g.setShape(GradientDrawable.OVAL);
        g.setColor(active ? color : (color & 0x00FFFFFF) | 0x73000000);
        fill.setBackground(g);
        // the inner gap: the fill is inset 5dp inside the 24dp ring
        fl.addView(fill, new FrameLayout.LayoutParams(
                Fx.dp(c, 14), Fx.dp(c, 14), Gravity.CENTER));
        fl.setLayoutParams(new ViewGroup.LayoutParams(Fx.dp(c, 24), Fx.dp(c, 24)));
        return fl;
    }

    /**
     * v1.4.37-beta11 (P3) — THE COMPACT COLOUR SHEET (the thick-list fix,
     * the maintainer's field ask: the group 3-dot's colour option rendered
     * an 8-row text list — "very thick"). The palette icon + title on a
     * slim top line, every colour dot on ONE horizontal line below it
     * (22-24dp circles, 10dp spacing, the white-ring + inner-gap active
     * treatment, the 45%-alpha inactive) — the whole sheet ~64dp tall.
     * Tap picks + dismisses (the picker family's contract).
     */
    public static void choiceSheetColors(final Activity a, String title,
            int[] colors, String[] names, int selected, final Pick onPick) {
        LinearLayout body = sheetBody(a);
        // the slim top line: the palette glyph + the title
        LinearLayout head = new LinearLayout(a);
        head.setOrientation(LinearLayout.HORIZONTAL);
        head.setGravity(Gravity.CENTER_VERTICAL);
        head.setPadding(Fx.dp(a, 4), Fx.dp(a, 12), Fx.dp(a, 4), Fx.dp(a, 8));
        ImageView pal = new ImageView(a);
        pal.setImageResource(R.drawable.ic_palette);
        pal.setColorFilter(Fx.dim(a));
        head.addView(pal, new LinearLayout.LayoutParams(Fx.dp(a, 20), Fx.dp(a, 20)));
        TextView t = new TextView(a);
        t.setText(title);
        t.setTextSize(18);
        t.setTypeface(medium());
        t.setTextColor(Fx.txt(a));
        LinearLayout.LayoutParams tlp = new LinearLayout.LayoutParams(-2, -2);
        tlp.leftMargin = Fx.dp(a, 10);
        head.addView(t, tlp);
        if (names != null && selected >= 0 && selected < names.length) {
            TextView cur = new TextView(a);
            cur.setText(names[selected]);
            cur.setTextSize(12.5f);
            cur.setTextColor(Fx.accentText(a));
            LinearLayout.LayoutParams clp = new LinearLayout.LayoutParams(0, -2, 1f);
            clp.leftMargin = Fx.dp(a, 8);
            head.addView(cur, clp);
        }
        body.addView(head, new LinearLayout.LayoutParams(-1, -2));
        final Dialog[] dRef = new Dialog[1];
        LinearLayout row = new LinearLayout(a);
        row.setOrientation(LinearLayout.HORIZONTAL);
        row.setGravity(Gravity.CENTER);
        row.setPadding(Fx.dp(a, 16), Fx.dp(a, 10), Fx.dp(a, 16), Fx.dp(a, 16));
        for (int i = 0; i < colors.length; i++) {
            final int idx = i;
            FrameLayout dot = colorDot(a, colors[i], i == selected);
            if (names != null && i < names.length)
                dot.setContentDescription(names[i]);
            LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(
                    Fx.dp(a, 24), Fx.dp(a, 24));
            if (i > 0) lp.leftMargin = Fx.dp(a, 10);
            dot.setOnClickListener(v -> {
                tap(v);
                try { TransitionFx.dismissSheet(dRef[0]); } catch (Throwable ignored) {}
                onPick.pick(idx);
            });
            row.addView(dot, lp);
        }
        body.addView(row, new LinearLayout.LayoutParams(-1, -2));
        // v1.4.37-beta83 (P0) — the universal press restore
        PressFx.attachTree(body);
        dRef[0] = showSheet(a, body);
    }

    // ------------------------------------------------- v1.4.37-beta12 (P2) the unified tile law

    /**
     * v1.4.37-beta13 (P6) — THE CANONICAL TILE SIDE: the one number every
     * button tile in the app sizes itself by. v1.4.37-beta14 (P1): the
     * number is now THE LAW (the maintainer's ask: "make all the tiles
     * anywhere in the entire app the same dimension — the dimension of
     * the quick settings one is nice") — the historical derivation (the
     * screen minus the 24dp peek, minus the 2x12dp page padding, minus
     * the 4x6dp tile pitch, over 4 columns) stays as the NUMBER the
     * maintainer called nice, and every tile surface renders at exactly
     * this side (see gridCols/gridSide/gridGap for the row geometry).
     */
    public static int tileSide(Context c) {
        int w = c.getResources().getDisplayMetrics().widthPixels;
        int side = (w - Fx.dp(c, 24) - Fx.dp(c, 12) * 2 - Fx.dp(c, 3) * 2 * 4) / 4;
        // v1.4.37-beta15 (P1) — THE 20% SMALLER LAW (the maintainer's field
        // ask: "make the tiles 20% smaller"): the canonical number shrinks
        // by a fifth everywhere at once — every surface that sizes itself
        // by this side (the QS matrix, the dock-era editors, the 3-dot
        // grids, the strips' cards) inherits the smaller tile.
        side = side * 4 / 5;
        // v1.4.37-beta16 (P1) — THE HONEST 20% NUMBER: the floor drops
        // 60 -> 56dp so a 360dp-class field renders the true ×4/5 side
        // (57dp — beta15's 60dp floor quietly rounded "20% smaller" up to
        // ~17%; the sub-label never clips: the strips' cards carry no
        // sub and the matrix rows are weighted, always taller than the
        // side). 56dp protects the 320dp-class anatomy the same way.
        return Math.max(Fx.dp(c, 56), side);
    }

    /**
     * v1.4.37-beta14 (P2) — THE CANONICAL GRID GEOMETRY, resolution-first
     * (the maintainer's ask: "first check for the screen resolution, then
     * calculate how to space the tiles to spread them evenly across the
     * screen maintaining a clean cutoff border around"): ONE helper
     * triple every tile grid in the app reads — the quick settings
     * matrix, the in-sheet grid editor and the 3-dot page grid all
     * spread tiles at THE canonical side with THE computed gap, so every
     * grid reads as the same geometry on the same screen. The math:
     * read the REAL screen width, subtract the 2x12dp clean cutoff
     * border, keep every tile at [gridSide] (the canonical dimension),
     * and spend every leftover pixel on the gaps — (avail − cols x
     * side) / (cols − 1) — so a row spans edge to edge with NO dead
     * band after the tiles. v1.4.37-beta16 (P1): the phone field is FOUR
     * columns, always (the 4×4 law — the dense-pack growth read as
     * congestion); only a genuinely wide pane grows the count.
     */
    public static int gridCols(Context c) {
        int w = c.getResources().getDisplayMetrics().widthPixels;
        int avail = w - Fx.dp(c, 24);
        // v1.4.37-beta16 (P1) — THE 4×4 LAW (the maintainer's field verdict
        // on beta15: "don't try to make a 4*5 matrix, everything looks
        // congested now. Move back to 4*4 square icons just 20% smaller
        // with uniform gaps and spaces to fit the 4*4 in screen width"):
        // THE DENSE-PACK LAW IS RETIRED — the beta15 column growth (5
        // columns on every real phone) read as congestion, so a phone
        // field is FOUR columns, ALWAYS; the leftover the smaller tile
        // frees is spent on the UNIFORM gaps (gridGap's even spread
        // fills the width edge to edge — the default 15-tile set + the
        // pinned Customize lands on EXACTLY ONE full 4×4 page again, the
        // beta12 promise). Only a genuinely WIDE field (a tablet or
        // landscape pane, where four columns would balloon a tile+gap
        // past 100dp) grows the count again — never a phone.
        // (the beta15 dense-pack law's hidden second job was the wide-pane
        // FIT guard — its replacement must keep it: the growth condition
        // now carries BOTH the 100dp ceiling AND the cols x side <= avail
        // fit check, so a wide pane never grows past what its tiles fill —
        // at 720dp: side=129, five columns spend 645 of the 696dp avail
        // (a sixth would need 774 — the growth stops, the leftover rides
        // the gaps))
        int cols = 4;
        int side = tileSide(c);
        while (cols < 8 && avail / cols > Fx.dp(c, 100)
                && (cols + 1) * side <= avail) {
            cols++;
        }
        return cols;
    }

    /** the canonical grid's tile side (== tileSide on phones; trimmed by
     *  the wider column count on wide screens). */
    public static int gridSide(Context c) {
        // v1.4.37-beta15 (P1): the >100dp trim branch RETIRED — the
        // dense-pack column count keeps the even gap at ~12dp on every
        // width, so the canonical side IS the rendered side everywhere
        return tileSide(c);
    }

    /** the canonical grid's even horizontal gap — computed from the real
     *  resolution so the tiles spread evenly across the whole field. */
    public static int gridGap(Context c) {
        int w = c.getResources().getDisplayMetrics().widthPixels;
        int avail = w - Fx.dp(c, 24);
        int cols = gridCols(c);
        int side = gridSide(c);
        return Math.max(Fx.dp(c, 4),
                (avail - cols * side) / Math.max(1, cols - 1));
    }

    /**
     * v1.4.37-beta15 (P2) — THE TIGHTER VERTICAL RHYTHM (the maintainer's
     * field ask: "reduce the vertical gaps between them a bit everywhere"):
     * the vertical pitch between tile rows rides a QUARTER-TIGHTER gap
     * than the horizontal even spread — every tile grid (the quick
     * settings matrix, the grid editor, the 3-dot page grid) spaces its
     * ROWS by THIS gap while the horizontal spread stays the full
     * computed gap (the rows read denser top-to-bottom, the edge-to-edge
     * horizontal law untouched).
     */
    public static int gridGapV(Context c) {
        return Math.max(Fx.dp(c, 8), gridGap(c) * 3 / 4);
    }

    /**
     * v1.4.37-beta17 (P1) — THE SQUARE-ER TILE LAW (the maintainer's field
     * ask on beta16: "make the tiles in quick settings square-er, like
     * make them wider, that will use a bit more of the empty spaces
     * properly"). THE CORPSE: beta16's 4×4 law kept the canonical 57dp
     * side and spent the smaller tile's leftover ENTIRELY on the gaps —
     * on a 360dp field that ballooned the gap to 36dp, so the WEIGHTED
     * matrix tiles landed ~54dp wide while their cells' weighted HEIGHT
     * grew to ~67dp: the tiles read as PORTRAIT rectangles floating in
     * fat empty gutters. THE LAW (the beta13 square-ish law, returned):
     * the MATRIX's horizontal gap CAPS at the 16dp comfort band — the
     * leftover the cap frees goes into the WEIGHTED tile WIDTH (a tile
     * fills its cell edge to edge), so the phone field renders ~72dp
     * wide × ~70dp tall tiles reading as SQUARES with calm uniform
     * gutters. The FIXED-SIDE grids (the 3-dot page grid, the card
     * strips) keep [gridGap] — their tiles cannot widen, so their even
     * spread stays the no-dead-band law; only the two WEIGHTED surfaces
     * (the sheet matrix + the grid editor's cells, which render the
     * matrix's own tiles) ride the capped [matrixGap].
     */
    public static int matrixGap(Context c) {
        return Math.min(gridGap(c), Fx.dp(c, 16));
    }

    /** the matrix's vertical pitch — the same quarter-tighter rhythm the
     *  grids ride, computed from the CAPPED gap (the wide beta16 gapV
     *  was the portrait-tile corpse's other half). */
    public static int matrixGapV(Context c) {
        return Math.max(Fx.dp(c, 8), matrixGap(c) * 3 / 4);
    }

    /**
     * the matrix tile's WIDTH — the number the weighted 4×4 cells land on:
     * the row width (the screen minus the clamped pay-for padding) minus
     * the capped gaps, over the columns. The grid editor sizes its own
     * cells by THIS number so the editor renders the tile the sheet
     * renders (one anatomy, both doors).
     */
    public static int matrixTileW(Context c) {
        int w = c.getResources().getDisplayMetrics().widthPixels;
        int cols = gridCols(c);
        int gap = matrixGap(c);
        int rowW = w - 2 * Math.max(0, gridPad(c) - gap / 2);
        return Math.max(Fx.dp(c, 44), (rowW - cols * gap) / cols);
    }

    /** the canonical grid's clean cutoff border (the outer frame every
     *  tile row keeps around it: the host's own padding + the half-gap
     *  cell margins land on exactly this number). */
    public static int gridPad(Context c) { return Fx.dp(c, 12); }

    /**
     * v1.4.37-beta16 (P2) — THE NO-CUTOFF STRIP LAW (the maintainer's
     * field report: "the buttons in site settings get cut of screen now,
     * adjust or keep a safeguard to avoid off screening icons").
     * THE CORPSE: a horizontal tile strip sized its tiles at the bare
     * canonical side and let the scroller clip whatever did not fit —
     * the 3-dot sheet's five-tile quick-action strip needed
     * 5×side + 5×gap of width and only had screenW − 2×hostPad, so the
     * last tile rendered half off-screen with no affordance. THE LAW:
     * a strip MEASURES its host width first, and the tile side becomes
     * the LARGEST square that actually FITS — side =
     * (avail − (n−1)×minGap − 2×pad) / n, capped at the canonical side
     * and floored at 44dp (the label legibility line). A strip that
     * still cannot fit at the floor keeps scrolling — but an icon is
     * never cut off just because the count grew or the screen narrowed.
     * Every strip host (the sheets' card strips, the 3-dot quick-action
     * strip) rides this one helper.
     *
     * @param n        the tile count the strip must show
     * @param hostPadDp the horizontal padding the strip's OWN host eats
     *                 on each side (the sheet body's inset)
     * @param minGapDp the smallest gap between neighbouring tiles
     */
    public static int stripSide(Context c, int n, int hostPadDp, int minGapDp) {
        int w = c.getResources().getDisplayMetrics().widthPixels;
        int avail = w - Fx.dp(c, hostPadDp) * 2;
        int fit = (avail - Math.max(0, n - 1) * Fx.dp(c, minGapDp)) / Math.max(1, n);
        return Math.max(Fx.dp(c, 44), Math.min(gridSide(c), fit));
    }

    /**
     * v1.4.37-beta12 (P2) — THE UNIFIED TILE LAW (the maintainer's field
     * ask: "a lot of the tiles/buttons are not consistent in the several
     * different menus and settings. Make these consistent and same
     * style/size/colour throughout"). ONE recipe now owns every button
     * TILE in the app — the quick settings sheet's tiles, the 3-dot
     * sheet's compact grids and the quick-action strip all render
     * through this builder (the quick settings' own ON/OFF paint rides
     * the [active] flag):
     *  - the SURFACE: 16dp corners, the elevated neutral + the 1px
     *    hairline (OFF — the calm resting tile) vs the soft 13% accent
     *    tint over the card + the accent hairline (ON — the live toggle);
     *  - the GLYPH: 24dp, accent when ON, primary text when OFF;
     *  - the LABEL: 11.5sp medium, single line, END-ellipsized, centered;
     *    accent-text when ON, primary when OFF;
     *  - the optional SUB line (the live state sub-label — the quick
     *    settings' own legibility law): 10sp secondary/accent-text;
     *  - the shared feel: the spring press, the hold-to-explain hint, the
     *    76dp minimumHeight floor (the fontScale law) and a CENTERED
     *    content stack so a tile scaled by its weighted row (the 4x4
     *    matrix's fill law) never reads top-heavy.
     */
    /**
     * v1.4.37-beta13 (P1) — THE DESTRUCTIVE ARM of the unified tile: the
     * same surface and anatomy, but the glyph AND the label paint the
     * muted red of the zen action sheet's destructive family (0xFFEF4444)
     * — the quick settings' Close Bolt dock tile ("use the red power
     * button icon for the close bolt").
     */
    public static android.widget.LinearLayout zenTile(final Context c, int icon,
            String label, String sub, boolean active, String hint,
            final Runnable onClick, final boolean destructive) {
        final int red = 0xFFEF4444;
        int accent = Fx.accent(c);
        android.widget.LinearLayout cell = new android.widget.LinearLayout(c);
        cell.setOrientation(android.widget.LinearLayout.VERTICAL);
        cell.setGravity(Gravity.CENTER);
        // v1.4.37-beta15 (P1) — THE COMPACT ANATOMY: the tile is 20%
        // smaller, so its content stack compacts with it — the paddings
        // 10/8 -> 6/4, the glyph 24 -> 20dp, the label 11.5 -> 11sp, the
        // sub 10 -> 9.5sp, the stack margins 6/2 -> 4/1dp (the whole
        // stack now lands inside ~60dp, comfortably inside the smaller
        // canonical square at every width; the 64dp fontScale floor
        // caps itself by the side so a wrap-content host never clips)
        cell.setPadding(Fx.dp(c, 4), Fx.dp(c, 6), Fx.dp(c, 4), Fx.dp(c, 4));
        cell.setMinimumHeight(Math.min(Fx.dp(c, 64), tileSide(c)));
        GradientDrawable bg = new GradientDrawable();
        if (active) {
            // THE ON PAINT (the quick settings' own law): the 13% accent
            // tint over the card + the 1px accent hairline
            bg.setColor(androidx.core.graphics.ColorUtils
                    .blendARGB(com.bolt.browser.util.ZenTokens.card(c), accent, 0.13f));
            bg.setCornerRadius(Fx.dp(c, 16));
            bg.setStroke(Math.max(1, Fx.dp(c, 1)), accent);
        } else {
            bg.setColor(com.bolt.browser.util.ZenTokens.elevated(c));
            bg.setCornerRadius(Fx.dp(c, 16));
            bg.setStroke(Math.max(1, Fx.dp(c, 1)),
                    com.bolt.browser.util.ZenTokens.hairline(c));
        }
        cell.setBackground(bg);
        ImageView iv = new ImageView(c);
        iv.setImageResource(icon);
        iv.setColorFilter(destructive ? red
                : (active ? accent : com.bolt.browser.util.ZenTokens.textPrimary(c)));
        cell.addView(iv, new android.widget.LinearLayout.LayoutParams(
                Fx.dp(c, 20), Fx.dp(c, 20)));
        TextView lab = new TextView(c);
        lab.setText(label);
        lab.setTextSize(11f);
        lab.setTypeface(medium());
        lab.setIncludeFontPadding(false);           // the fontScale law
        lab.setMaxLines(1);
        lab.setSingleLine();
        lab.setEllipsize(android.text.TextUtils.TruncateAt.END);
        lab.setGravity(Gravity.CENTER);
        lab.setTextColor(destructive ? red
                : (active ? Fx.accentText(c)
                : com.bolt.browser.util.ZenTokens.textPrimary(c)));
        android.widget.LinearLayout.LayoutParams llp =
                new android.widget.LinearLayout.LayoutParams(-1, -2);
        llp.topMargin = Fx.dp(c, 4);
        cell.addView(lab, llp);
        if (sub != null && !sub.isEmpty()) {
            TextView s = new TextView(c);
            s.setText(sub);
            s.setTextSize(9.5f);
            s.setIncludeFontPadding(false);
            s.setMaxLines(1);
            s.setEllipsize(android.text.TextUtils.TruncateAt.END);
            s.setGravity(Gravity.CENTER);
            s.setTextColor(active ? Fx.accentText(c)
                    : com.bolt.browser.util.ZenTokens.textSecondary(c));
            android.widget.LinearLayout.LayoutParams slp =
                    new android.widget.LinearLayout.LayoutParams(-1, -2);
            slp.topMargin = Fx.dp(c, 1);
            cell.addView(s, slp);
        }
        cell.setOnClickListener(v -> {
            tap(v);
            if (onClick != null) onClick.run();
        });
        if (hint != null) BoltHintPopup.attach(cell, label, hint);
        MenuCards.press(cell);
        return cell;
    }

    /** the original 7-arg signature — every existing caller (the quick
     *  settings cells, the compact grids, the strips) routes through the
     *  builder above; [destructive] defaults to false. */
    public static android.widget.LinearLayout zenTile(final Context c, int icon,
            String label, String sub, boolean active, String hint, final Runnable onClick) {
        return zenTile(c, icon, label, sub, active, hint, onClick, false);
    }

    /**
     * v1.4.37-beta15 (P4) — THE DOCK BAR BUTTON (the maintainer's field
     * ask: "in the quick settings, the bottom 3 buttons don't have to
     * follow the general tiles — make them as needed to fill the bottom
     * bar space"): the fixed last line renders as a proper BOTTOM BAR of
     * three WIDE buttons, not three little square tiles — the caller
     * hosts them at weighted widths so the trio FILLS the bar edge to
     * edge. The button keeps the tile family's own paint (the elevated
     * surface + the hairline, the destructive red arm for the power
     * door, the spring press, the hold-to-explain) but reads as a bar
     * member: the HORIZONTAL anatomy (a 20dp glyph beside a single-line
     * 11.5sp medium label — a third of a phone bar is ~120dp, so the
     * label sizes for that), one comfortable 52dp height, 14dp corners.
     * [highlight] paints the accent arm (the edit-mode cue — the bar
     * buttons read as editable while the customizer is open).
     */
    public static android.widget.LinearLayout zenBarTile(final Context c, int icon,
            String label, boolean destructive, boolean highlight, String hint,
            final Runnable onClick) {
        final int red = 0xFFEF4444;
        int accent = Fx.accent(c);
        android.widget.LinearLayout cell = new android.widget.LinearLayout(c);
        cell.setOrientation(android.widget.LinearLayout.HORIZONTAL);
        cell.setGravity(Gravity.CENTER);
        cell.setPadding(Fx.dp(c, 6), Fx.dp(c, 6), Fx.dp(c, 6), Fx.dp(c, 6));
        cell.setMinimumHeight(Fx.dp(c, 52));
        GradientDrawable bg = new GradientDrawable();
        if (highlight) {
            bg.setColor(androidx.core.graphics.ColorUtils
                    .blendARGB(com.bolt.browser.util.ZenTokens.card(c), accent, 0.13f));
            bg.setCornerRadius(Fx.dp(c, 14));
            bg.setStroke(Math.max(1, Fx.dp(c, 1)), accent);
        } else {
            bg.setColor(com.bolt.browser.util.ZenTokens.elevated(c));
            bg.setCornerRadius(Fx.dp(c, 14));
            bg.setStroke(Math.max(1, Fx.dp(c, 1)),
                    com.bolt.browser.util.ZenTokens.hairline(c));
        }
        cell.setBackground(bg);
        ImageView iv = new ImageView(c);
        iv.setImageResource(icon);
        iv.setColorFilter(destructive ? red
                : (highlight ? accent : com.bolt.browser.util.ZenTokens.textPrimary(c)));
        cell.addView(iv, new android.widget.LinearLayout.LayoutParams(
                Fx.dp(c, 20), Fx.dp(c, 20)));
        TextView lab = new TextView(c);
        lab.setText(label);
        lab.setTextSize(11.5f);
        lab.setTypeface(medium());
        lab.setIncludeFontPadding(false);
        lab.setMaxLines(1);
        lab.setSingleLine();
        lab.setEllipsize(android.text.TextUtils.TruncateAt.END);
        lab.setGravity(Gravity.CENTER);
        lab.setTextColor(destructive ? red
                : (highlight ? Fx.accentText(c)
                : com.bolt.browser.util.ZenTokens.textPrimary(c)));
        android.widget.LinearLayout.LayoutParams llp =
                new android.widget.LinearLayout.LayoutParams(-2, -2);
        llp.leftMargin = Fx.dp(c, 6);
        cell.addView(lab, llp);
        cell.setOnClickListener(v -> {
            tap(v);
            if (onClick != null) onClick.run();
        });
        if (hint != null) BoltHintPopup.attach(cell, label, hint);
        MenuCards.press(cell);
        return cell;
    }

    // ------------------------------------------------- v1.4.37-beta10 (P4) the zen action sheet

    /**
     * v1.4.37-beta10 (P4) — THE ZEN ACTION SHEET (the maintainer's field
     * ask: "make these sort of menu's design better. Surprise me" — the
     * Zen-browser-inspired redesign of every tab/group ACTION menu):
     * a title + caption over a PRIMARY filled accent row (the star
     * action — the Zen primary-command pattern) and ONE grouped inset
     * card of icon rows:
     *   - every row wears a 36dp GLYPH WELL (the elevated surface + the
     *     hairline, the accent glyph inside) beside a 15sp medium label —
     *     the icon-chip language of Zen's command palettes;
     *   - hairline dividers live INSIDE the card; the DESTRUCTIVE family
     *     (red glyph + red label) separates under a breathing gap at the
     *     tail;
     *   - the SPRING PRESS + the hold-to-explain BoltHintPopup ride every
     *     row; a tap dismisses the sheet THEN runs (the action-menu
     *     contract choiceSheet always owned);
     *   - the whole sheet rides the shared sheet door — SwipeDismissLayout
     *     inside, morph-in, the night veil.
     * A row may carry a TRAILING accessory (a live color swatch): a
     * self-sized view the caller builds.
     */
    public static class ActionRow {
        public final int icon;
        public final String label;
        public final String hint;
        public final boolean destructive;
        public final Runnable run;
        /** optional trailing accessory (self-sized: a swatch, a value) */
        public View trailing;

        public ActionRow(int icon, String label, String hint,
                boolean destructive, Runnable run) {
            this.icon = icon;
            this.label = label;
            this.hint = hint;
            this.destructive = destructive;
            this.run = run;
        }
    }

    /** the zen action sheet itself: [title + caption] over [primary?] over
     *  the grouped card of rows. Null primary/subtitle skip their tier. */
    public static android.app.Dialog actionSheet(Activity a, String title,
            String subtitle, ActionRow primary, java.util.List<ActionRow> rows) {
        LinearLayout body = sheetBody(a);
        TextView t = new TextView(a);
        t.setText(title);
        t.setTextSize(18);
        t.setTypeface(medium());
        t.setTextColor(Fx.txt(a));
        t.setPadding(Fx.dp(a, 4), Fx.dp(a, 12), Fx.dp(a, 4),
                subtitle == null || subtitle.isEmpty() ? Fx.dp(a, 6) : Fx.dp(a, 2));
        body.addView(t, new LinearLayout.LayoutParams(-1, -2));
        if (subtitle != null && !subtitle.isEmpty()) {
            TextView cap = new TextView(a);
            cap.setText(subtitle);
            cap.setTextSize(12.5f);
            cap.setTextColor(Fx.dim(a));
            cap.setPadding(Fx.dp(a, 4), 0, Fx.dp(a, 4), Fx.dp(a, 6));
            body.addView(cap, new LinearLayout.LayoutParams(-1, -2));
        }
        final Dialog[] dRef = new Dialog[1];
        // ---- the PRIMARY row: the filled accent band (the star action) ----
        if (primary != null) {
            LinearLayout pr = new LinearLayout(a);
            pr.setOrientation(LinearLayout.HORIZONTAL);
            pr.setGravity(Gravity.CENTER);
            GradientDrawable pg = pill(Fx.accent(a));
            pg.setCornerRadius(Fx.dp(a, 14));
            pr.setBackground(ripple(pg));
            pr.setMinimumHeight(Fx.dp(a, 50));
            pr.setPadding(Fx.dp(a, 18), 0, Fx.dp(a, 18), 0);
            ImageView piv = new ImageView(a);
            piv.setImageResource(primary.icon);
            piv.setColorFilter(Fx.onAccent(a));
            pr.addView(piv, new LinearLayout.LayoutParams(Fx.dp(a, 20), Fx.dp(a, 20)));
            TextView pt = new TextView(a);
            pt.setText(primary.label);
            pt.setTextSize(15.5f);
            pt.setTypeface(medium());
            pt.setTextColor(Fx.onAccent(a));
            LinearLayout.LayoutParams ptl = new LinearLayout.LayoutParams(-2, -2);
            ptl.leftMargin = Fx.dp(a, 10);
            pr.addView(pt, ptl);
            final ActionRow fp = primary;
            pr.setOnClickListener(v -> {
                tap(v);
                try { TransitionFx.dismissSheet(dRef[0]); } catch (Throwable ignored) {}
                if (fp.run != null) fp.run.run();
            });
            MenuCards.press(pr);
            LinearLayout.LayoutParams plp = new LinearLayout.LayoutParams(-1, Fx.dp(a, 50));
            plp.topMargin = Fx.dp(a, 8);
            body.addView(pr, plp);
        }
        // ---- the grouped inset card of rows ----
        LinearLayout card = new LinearLayout(a);
        card.setOrientation(LinearLayout.VERTICAL);
        card.setBackground(ZenTokens.cardBg(a, 16));
        card.setPadding(0, Fx.dp(a, 4), 0, Fx.dp(a, 4));
        boolean prevDestructive = false;
        for (int i = 0; i < rows.size(); i++) {
            final ActionRow r = rows.get(i);
            if (i > 0) {
                View d = new View(a);
                d.setBackground(ZenTokens.divider(a));
                LinearLayout.LayoutParams dlp = new LinearLayout.LayoutParams(
                        -1, Math.max(1, Fx.dp(a, 1)));
                dlp.leftMargin = Fx.dp(a, 16);
                dlp.rightMargin = Fx.dp(a, 16);
                // the destructive family separates under a breathing gap
                if (r.destructive && !prevDestructive) dlp.topMargin = Fx.dp(a, 6);
                card.addView(d, dlp);
            }
            prevDestructive = r.destructive;
            LinearLayout row = new LinearLayout(a);
            row.setOrientation(LinearLayout.HORIZONTAL);
            row.setGravity(Gravity.CENTER_VERTICAL);
            row.setMinimumHeight(Fx.dp(a, 52));
            row.setPadding(Fx.dp(a, 14), Fx.dp(a, 9), Fx.dp(a, 14), Fx.dp(a, 9));
            // the glyph well: a 36dp elevated square + the hairline ring
            FrameLayout well = new FrameLayout(a);
            GradientDrawable wg = new GradientDrawable();
            wg.setColor(ZenTokens.elevated(a));
            wg.setCornerRadius(Fx.dp(a, 11));
            wg.setStroke(Math.max(1, Fx.dp(a, 1)), ZenTokens.hairline(a));
            well.setBackground(wg);
            ImageView iv = new ImageView(a);
            iv.setImageResource(r.icon);
            iv.setColorFilter(r.destructive ? 0xFFEF4444 : Fx.accent(a));
            well.addView(iv, new FrameLayout.LayoutParams(
                    Fx.dp(a, 19), Fx.dp(a, 19), Gravity.CENTER));
            row.addView(well, new LinearLayout.LayoutParams(Fx.dp(a, 36), Fx.dp(a, 36)));
            TextView l = new TextView(a);
            l.setText(r.label);
            l.setTextSize(15f);
            l.setTypeface(medium());
            l.setTextColor(r.destructive ? 0xFFEF4444 : Fx.txt(a));
            LinearLayout.LayoutParams llp = new LinearLayout.LayoutParams(0, -2, 1f);
            llp.leftMargin = Fx.dp(a, 13);
            row.addView(l, llp);
            if (r.trailing != null) {
                // v1.4.37-beta13 (P5a) — THE SELF-SIZED TRAILING LAW: a
                // plain View with no intrinsic size (the Color row's live
                // swatch) measures to the FULL remaining width under
                // wrap_content — the "color option is 3 times wider than
                // the other options" corpse (a wide stretched oval). A
                // non-text, non-container trailing gets an explicit 22dp
                // square; a text-bearing accessory keeps wrap_content.
                boolean plain = !(r.trailing instanceof TextView)
                        && !(r.trailing instanceof android.view.ViewGroup);
                LinearLayout.LayoutParams tlp = plain
                        ? new LinearLayout.LayoutParams(Fx.dp(a, 22), Fx.dp(a, 22))
                        : new LinearLayout.LayoutParams(-2, -2);
                tlp.leftMargin = Fx.dp(a, 10);
                row.addView(r.trailing, tlp);
            }
            row.setOnClickListener(v -> {
                tap(v);
                try { TransitionFx.dismissSheet(dRef[0]); } catch (Throwable ignored) {}
                if (r.run != null) r.run.run();
            });
            if (r.hint != null && !r.hint.isEmpty())
                BoltHintPopup.attach(row, r.label, r.hint);
            MenuCards.press(row);
            card.addView(row, new LinearLayout.LayoutParams(-1, -2));
        }
        LinearLayout.LayoutParams clp = new LinearLayout.LayoutParams(-1, -2);
        clp.topMargin = Fx.dp(a, 10);
        body.addView(card, clp);
        dRef[0] = showSheet(a, body);
        return dRef[0];
    }
}
