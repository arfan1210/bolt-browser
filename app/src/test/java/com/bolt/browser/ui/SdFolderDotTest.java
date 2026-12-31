package com.bolt.browser.ui;

import android.graphics.PorterDuffColorFilter;
import android.graphics.drawable.GradientDrawable;
import android.graphics.drawable.RippleDrawable;
import android.view.View;
import android.view.ViewGroup;
import android.widget.GridLayout;
import android.widget.ImageButton;

import com.bolt.browser.core.Tab;
import com.bolt.browser.util.Fx;

import org.junit.Test;
import org.junit.runner.RunWith;
import org.robolectric.Robolectric;
import org.robolectric.RobolectricTestRunner;
import org.robolectric.annotation.Config;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertNotNull;
import static org.junit.Assert.assertTrue;

/**
 * v1.4.37-beta113 (P7) — THE IN-GROUP SHORTCUT 3-DOT. The owner's Image C:
 * inside a shortcut-group window every member tile showed a solid dark
 * dot/box where the overflow menu affordance belongs, while the app's other
 * 3-dot buttons render fine. Root cause: sdWinAddCell set the opaque
 * surface+outline circle (bg_tab_btn) and then let Ui.iconify REPLACE it
 * with a dark surface2 rounded-rect, the glyph left at Fx.tint on a 20dp
 * view — a dark slab with three ~1.5dp dots. These probes pin the fixed
 * shape: the circle background survives, the glyph tint is a LIVE theme
 * token (never black), the target is a tappable 24dp.
 */
@RunWith(RobolectricTestRunner.class)
@Config(sdk = 34)
public class SdFolderDotTest {

    private static BrowserActivity fresh() {
        BrowserActivity a = Robolectric.buildActivity(BrowserActivity.class).setup().get();
        synchronized (a.tm.tabs) { a.tm.tabs.clear(); }
        a.tm.addTab(new Tab());
        a.tm.active = 0;
        a.showTab(0);
        return a;
    }

    private static View byDesc(View v, String want) {
        if (v == null) return null;
        CharSequence cd = v.getContentDescription();
        if (cd != null && want.contentEquals(cd)) return v;
        if (v instanceof ViewGroup) {
            ViewGroup g = (ViewGroup) v;
            for (int i = 0; i < g.getChildCount(); i++) {
                View r = byDesc(g.getChildAt(i), want);
                if (r != null) return r;
            }
        }
        return null;
    }

    private static ImageButton memberMenu(BrowserActivity a) {
        GridLayout grid = new GridLayout(a);
        a.sdWinAddCell(grid, Fx.dp(a, 72), Fx.txt(a),
                "https://example.com/", "Example", 0);
        View more = byDesc(grid, "Shortcut menu");
        assertNotNull("the in-group member tile carries its overflow menu button", more);
        assertTrue("the affordance is the 3-dot image button", more instanceof ImageButton);
        return (ImageButton) more;
    }

    /** THE HEADLINE: the circle background survives (the iconify corpse
     *  replaced it with a plain dark GradientDrawable). */
    @Test
    public void inGroupOverflow_keepsTheCircleBackground_notTheIconifySlab() {
        BrowserActivity a = fresh();
        ImageButton more = memberMenu(a);
        assertTrue("bg_tab_btn is a ripple-backed circle (reads on any skin)",
                more.getBackground() instanceof RippleDrawable);
        assertFalse("the iconify surface2 rounded-rect is GONE",
                more.getBackground() instanceof GradientDrawable);
    }

    /** the glyph tint is a live theme token — bright on dark skins, never
     *  the owner's black blob. (PorterDuffColorFilter exposes no color
     *  getter, so the exact Fx.txt value is pinned by the beta113 probe's
     *  source assertion; here: an explicit filter IS set, on the circle
     *  background that the corpse replaced.) */
    @Test
    public void inGroupOverflow_tintIsSet_onTheCircleItCanReadAgainst() {
        BrowserActivity a = fresh();
        ImageButton more = memberMenu(a);
        assertNotNull("an explicit tint is set", more.getColorFilter());
        assertTrue("the tint is a color filter",
                more.getColorFilter() instanceof PorterDuffColorFilter);
        // the circle it sits on is the opaque themed surface (never the
        // iconify slab) — the readable-on-any-skin combination
        assertTrue(more.getBackground() instanceof RippleDrawable);
    }

    /** the 3-dot is a real, tappable target (24dp, clickable, opens the
     *  item menu — the click listener is installed by the builder). */
    @Test
    public void inGroupOverflow_isATappable24dpTarget() {
        BrowserActivity a = fresh();
        ImageButton more = memberMenu(a);
        assertEquals("24dp square", Fx.dp(a, 24), more.getLayoutParams().width);
        assertEquals(Fx.dp(a, 24), more.getLayoutParams().height);
        assertTrue("clickable (opens the shortcut's menu)", more.isClickable());
        assertTrue("the glyph is set", more.getDrawable() != null);
    }
}
