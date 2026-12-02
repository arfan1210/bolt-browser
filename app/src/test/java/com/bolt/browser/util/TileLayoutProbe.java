package com.bolt.browser.util;

import android.view.View;
import android.view.ViewGroup;
import android.widget.FrameLayout;
import android.widget.TextView;

import androidx.recyclerview.widget.RecyclerView;

import org.junit.Test;
import org.junit.runner.RunWith;
import org.robolectric.RobolectricTestRunner;
import org.robolectric.annotation.Config;

import static org.junit.Assert.assertTrue;

/**
 * v1.4.37 wip5 (P6) — THE TILE LAYOUT PROBE (the task's 320/360/411 dp
 * verification): the Opera-style tile inflates at the three field widths
 * and, after a real measure+layout pass, ZERO text clips or overlaps —
 * the title's painted extent stays inside the tile minus the paddings,
 * and the title never underlaps the end slot (the switch/chevron zone
 * sits on the TOP row; the title row is full width BELOW it).
 *
 * The probe rides the REAL layout (res/layout/item_card_row.xml) through
 * the real inflation path, plus the TileTitles alternatives (the tile
 * title's length law: <=2 words).
 */
@RunWith(RobolectricTestRunner.class)
@Config(sdk = 34)
public class TileLayoutProbe {

    private static final int[] WIDTHS_DP = {320, 360, 411};

    private View inflateTile(int widthDp) {
        android.content.Context c = org.robolectric.Robolectric
                .buildActivity(android.app.Activity.class).setup().get();
        float dens = c.getResources().getDisplayMetrics().density;
        int widthPx = (int) (widthDp * dens);
        View tile = android.view.LayoutInflater.from(c)
                .inflate(com.bolt.browser.R.layout.item_card_row, null);
        FrameLayout host = new FrameLayout(c);
        host.addView(tile, new FrameLayout.LayoutParams(
                widthPx, ViewGroup.LayoutParams.WRAP_CONTENT));
        int heightSpec = View.MeasureSpec.makeMeasureSpec(0,
                View.MeasureSpec.UNSPECIFIED);
        int widthSpec = View.MeasureSpec.makeMeasureSpec(widthPx,
                View.MeasureSpec.EXACTLY);
        host.measure(widthSpec, heightSpec);
        host.layout(0, 0, host.getMeasuredWidth(), host.getMeasuredHeight());
        return tile;
    }

    @Test
    public void tileTitleNeverClipsOrUnderlaps_atFieldWidths() {
        for (int wdp : WIDTHS_DP) {
            View tile = inflateTile(wdp);
            TextView title = tile.findViewById(com.bolt.browser.R.id.tv_row_title);
            TextView sub = tile.findViewById(com.bolt.browser.R.id.tv_row_sub);
            View end = tile.findViewById(com.bolt.browser.R.id.fl_row_end);
            assertTrue("tile inflated at " + wdp + "dp", tile.getWidth() > 0);
            assertTrue("title exists", title != null);
            // the long-form setting names (the alternatives table's
            // victims — the LONGEST titles the settings screens carry)
            String[] longNames = {"Pull-to-refresh", "Background playback",
                    "Hide bars when scrolling", "Site settings",
                    "Same-site popups open in a new tab",
                    "Block third-party sites"};
            for (String name : longNames) {
                String shortForm = TileTitles.shorter(name);
                title.setText(shortForm);
                title.measure(View.MeasureSpec.makeMeasureSpec(
                                tile.getWidth() - tile.getPaddingLeft()
                                        - tile.getPaddingRight(),
                                View.MeasureSpec.AT_MOST),
                        View.MeasureSpec.makeMeasureSpec(0,
                                View.MeasureSpec.UNSPECIFIED));
                title.layout(tile.getPaddingLeft(), title.getTop(),
                        tile.getWidth() - tile.getPaddingRight(),
                        title.getBottom());
                // the painted width fits the available width (no clip)
                float painted = title.getPaint().measureText(shortForm);
                int avail = tile.getWidth() - tile.getPaddingLeft()
                        - tile.getPaddingRight();
                assertTrue("title \"" + shortForm + "\" paints " + painted
                                + " > avail " + avail + " at " + wdp + "dp",
                        painted <= avail);
                // the title row sits BELOW the end slot's zone (no
                // underlap: the end slot is top-right, the title below it)
                if (end != null && end.getVisibility() == View.VISIBLE) {
                    assertTrue("title underlaps the end slot at " + wdp + "dp",
                            title.getTop() >= end.getBottom()
                                    || title.getLeft() >= end.getRight()
                                    || title.getRight() <= end.getLeft());
                }
                if (sub != null && sub.getVisibility() == View.VISIBLE) {
                    assertTrue("sub underlaps the title at " + wdp + "dp",
                            sub.getTop() >= title.getBottom());
                }
            }
        }
    }

    @Test
    public void tileAlternatives_areTwoWordsOrFewer() {
        String[] names = {"Pull-to-refresh", "Background playback",
                "Hide bars when scrolling"};
        for (String n : names) {
            String s = TileTitles.shorter(n);
            assertTrue("the alternative for \"" + n + "\" is \""
                            + s + "\" (<=2 words)",
                    s.split(" ").length <= 2);
        }
    }
}
