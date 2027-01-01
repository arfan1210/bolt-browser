package com.bolt.browser.util;

import org.junit.Test;
import org.junit.runner.RunWith;
import org.robolectric.Robolectric;
import org.robolectric.RobolectricTestRunner;
import org.robolectric.annotation.Config;
import org.robolectric.annotation.GraphicsMode;

import android.graphics.Color;
import android.view.View;
import android.view.ViewGroup;
import android.widget.FrameLayout;
import android.widget.LinearLayout;
import android.widget.Space;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertNotNull;
import static org.junit.Assert.assertNull;
import static org.junit.Assert.assertTrue;

/**
 * v1.4.37-beta22 (P2a) — THE HOST-LAW GATE (the white-rectangle +
 * floating-buttons corpse). THE FIELD REPORT: scrolling down to hide the
 * bars left a WHITE RECTANGLE covering the lower screen, the BOTTOM BAR'S
 * BUTTONS floated near the TOP of the screen, and the hide read delayed.
 *
 * THE CORPSE (reproduced as the last probe below): the snap transition's
 * dust overlay was added to the bars' OWN PARENT — the weighted vertical
 * chrome column (top_group, weight-1 Space, dl_shelf, bottombar). A
 * positioned child (fixed bar height + the bottom bar's own top as
 * topMargin) appended to that column overflowed its measurement, the
 * weighted Space collapsed to ZERO, and the REAL bars were re-laid at the
 * TOP of the screen where their "+own-height" away-translations no longer
 * moved them off-screen: the bottom bar's opaque background painted a
 * white rectangle over the page and its buttons floated near the top —
 * the report, verbatim.
 *
 * THE LAW: the dust overlay rides the NEAREST FRAMELAYOUT ANCESTOR
 * (flRoot for the bars), positioned by the accumulated left/top +
 * translation chain. A FrameLayout's children are margin-positioned and
 * absolutely placed; a new child NEVER re-flows its siblings. The three
 * probes pin it: the column gains no child, the bottom bar keeps its
 * bottom-docked top, the dust lands in flRoot exactly over the bar.
 */
@RunWith(RobolectricTestRunner.class)
@Config(sdk = 34)
@GraphicsMode(GraphicsMode.Mode.NATIVE)
public class DustHostGateTest {

    /** the field's exact hierarchy shape (activity_browser.xml): a
     *  FrameLayout root, a vertical chrome column with a weight-1 Space,
     *  a top group and a bottom bar with OPAQUE backgrounds. */
    private static View[] rig() {
        final FrameLayout root = new FrameLayout(
                org.robolectric.RuntimeEnvironment.getApplication());
        LinearLayout column = new LinearLayout(root.getContext());
        column.setOrientation(LinearLayout.VERTICAL);
        LinearLayout top = new LinearLayout(root.getContext());
        top.setBackgroundColor(Color.rgb(32, 96, 200));
        LinearLayout bottom = new LinearLayout(root.getContext());
        bottom.setBackgroundColor(Color.rgb(200, 96, 32));
        Space gap = new Space(root.getContext());
        LinearLayout.LayoutParams glp = new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, 0, 1f);
        LinearLayout.LayoutParams tlp = new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, 160);
        LinearLayout.LayoutParams blp = new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, 148);
        root.addView(column, new FrameLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT,
                ViewGroup.LayoutParams.MATCH_PARENT));
        column.addView(top, tlp);
        column.addView(gap, glp);
        column.addView(bottom, blp);
        root.measure(View.MeasureSpec.makeMeasureSpec(1080, View.MeasureSpec.EXACTLY),
                View.MeasureSpec.makeMeasureSpec(2340, View.MeasureSpec.EXACTLY));
        root.layout(0, 0, 1080, 2340);
        return new View[]{root, column, top, bottom, gap};
    }

    /** THE HOST LAW: snapBars dusts from flRoot, and the chrome column is
     *  untouched — no overlay child, the bottom bar stays docked, the
     *  weighted Space keeps its height. (RED on the beta21 tree: the
     *  overlay rode the column and collapsed it.) */
    @Test
    public void snapBars_never_reflows_the_chrome_column() {
        View[] v = rig();
        FrameLayout root = (FrameLayout) v[0];
        LinearLayout column = (LinearLayout) v[1];
        View top = v[2], bottom = v[3], gap = v[4];
        int colKids = column.getChildCount();
        int bottomTop = bottom.getTop();
        int gapH = gap.getHeight();
        // warm the shadow clock past the 650ms bar-snap cooldown (a fresh
        // Robolectric clock sits at ~0 of uptime and would eat the first
        // storm — a test-environment artifact, never the field shape)
        android.os.SystemClock.setCurrentTimeMillis(
                android.os.SystemClock.elapsedRealtime() + 700L);

        TransitionFx.snapBars(top, bottom, null);

        // the column gained NO child (the overlay never enters it)
        assertEquals("the chrome column gained no dust child (the host law)",
                colKids, column.getChildCount());
        // the bottom bar keeps its bottom-docked top; the Space keeps its height
        assertEquals("the bottom bar stays docked at the bottom (no collapse)",
                bottomTop, bottom.getTop());
        assertEquals("the weighted Space keeps its height (no collapse)",
                gapH, gap.getHeight());
        // the dust rides the FrameLayout root, exactly over the bottom bar
        View dust = findDust(root);
        assertNotNull("the dust overlay exists (the samples drew; NATIVE graphics)",
                dust);
        assertTrue("the dust overlay rides a FrameLayout (the host law)",
                dust.getParent() == root);
        FrameLayout.LayoutParams lp = (FrameLayout.LayoutParams) dust.getLayoutParams();
        assertEquals("the dust sits exactly over the bar's left edge",
                bottom.getLeft(), lp.leftMargin);
        assertEquals("the dust sits exactly over the bar's top edge",
                bottomTop, lp.topMargin);
        assertEquals("the dust carries the bar's measured width",
                bottom.getWidth(), lp.width);
        assertEquals("the dust carries the bar's measured height",
                bottom.getHeight(), lp.height);
    }

    /** THE CORPSE EVIDENCE (the forever pin): the OLD shape — a positioned
     *  child appended to the weighted column with the bar's own top as
     *  topMargin — collapses the Space and re-lays the REAL bottom bar at
     *  the TOP of the screen. This is the exact geometry the host law
     *  exists to make impossible; if this probe ever fails, the rig has
     *  drifted and the gate above has stopped proving anything. */
    @Test
    public void the_weighted_column_corpse_still_reproduces() {
        View[] v = rig();
        final FrameLayout root = (FrameLayout) v[0];
        LinearLayout column = (LinearLayout) v[1];
        View top = v[2], bottom = v[3], gap = v[4];
        int bottomTop = bottom.getTop();
        int gapH = gap.getHeight();

        // the beta21 shape: MarginLayoutParams(w, h) + leftMargin/topMargin
        // appended to the bars' own parent
        View oldOverlay = new View(root.getContext());
        ViewGroup.MarginLayoutParams oldLp =
                new ViewGroup.MarginLayoutParams(bottom.getWidth(), bottom.getHeight());
        oldLp.leftMargin = bottom.getLeft();
        oldLp.topMargin = bottom.getTop();
        column.addView(oldOverlay, oldLp);
        root.measure(View.MeasureSpec.makeMeasureSpec(1080, View.MeasureSpec.EXACTLY),
                View.MeasureSpec.makeMeasureSpec(2340, View.MeasureSpec.EXACTLY));
        root.layout(0, 0, 1080, 2340);

        assertTrue("the corpse reproduces: the weighted Space collapsed to zero",
                gap.getHeight() < gapH);
        assertTrue("the corpse reproduces: the bottom bar floated up off the "
                        + "bottom edge (the floating-buttons report)",
                bottom.getTop() < bottomTop - 200);
        // clean the rig
        column.removeView(oldOverlay);
        root.measure(View.MeasureSpec.makeMeasureSpec(1080, View.MeasureSpec.EXACTLY),
                View.MeasureSpec.makeMeasureSpec(2340, View.MeasureSpec.EXACTLY));
        root.layout(0, 0, 1080, 2340);
        assertEquals("cleanup restored the dock", bottomTop, bottom.getTop());
    }

    private static View findDust(ViewGroup g) {
        for (int i = 0; i < g.getChildCount(); i++) {
            View c = g.getChildAt(i);
            Object t = c.getTag(com.bolt.browser.R.id.transition_dust);
            if (t instanceof Boolean) return c;
            if (c instanceof ViewGroup) {
                View deep = findDust((ViewGroup) c);
                if (deep != null) return deep;
            }
        }
        return null;
    }
}
