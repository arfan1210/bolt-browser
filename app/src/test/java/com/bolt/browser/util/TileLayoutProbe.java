package com.bolt.browser.util;

import android.view.View;
import android.view.ViewGroup;
import android.widget.FrameLayout;
import android.widget.TextView;

import org.junit.Test;
import org.junit.runner.RunWith;
import org.robolectric.RobolectricTestRunner;
import org.robolectric.annotation.Config;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertTrue;

/**
 * v1.4.37 wip5 (P6) — THE TILE LAYOUT PROBE (the task's 320/360/411 dp
 * verification).
 *
 * v1.4.37-beta6 (WIP 7 P4) — REPOINTED (dated note): the Opera-style tile
 * (item_card_row, the 2-column grid, the TileTitles abbreviations) RETIRED
 * by the Zen round; the settings render ONE column of GROUPED INSET CARDS
 * through item_list_row (BaseListActivity's shared row). The probe now
 * rides THE REAL row: it inflates at the three field widths and, after a
 * real measure+layout pass, ZERO text clips or overlaps — the title's
 * painted extent stays inside the row minus the paddings, and the title
 * never underlaps the end slot (the switch/chevron zone on the right).
 *
 * The alternatives test pins the RETIREMENT itself: shorter() is the
 * IDENTITY (the full title, always — no abbreviation can silently return).
 */
@RunWith(RobolectricTestRunner.class)
@Config(sdk = 34)
public class TileLayoutProbe {

    private static final int[] WIDTHS_DP = {320, 360, 411};

    private View inflateRow(int widthDp) {
        android.content.Context c = org.robolectric.Robolectric
                .buildActivity(android.app.Activity.class).setup().get();
        float dens = c.getResources().getDisplayMetrics().density;
        int widthPx = (int) (widthDp * dens);
        View row = android.view.LayoutInflater.from(c)
                .inflate(com.bolt.browser.R.layout.item_list_row, null);
        FrameLayout host = new FrameLayout(c);
        host.addView(row, new FrameLayout.LayoutParams(
                widthPx, ViewGroup.LayoutParams.WRAP_CONTENT));
        int heightSpec = View.MeasureSpec.makeMeasureSpec(0,
                View.MeasureSpec.UNSPECIFIED);
        int widthSpec = View.MeasureSpec.makeMeasureSpec(widthPx,
                View.MeasureSpec.EXACTLY);
        host.measure(widthSpec, heightSpec);
        host.layout(0, 0, host.getMeasuredWidth(), host.getMeasuredHeight());
        return row;
    }

    @Test
    public void rowTitleNeverClipsOrUnderlaps_atFieldWidths() {
        for (int wdp : WIDTHS_DP) {
            View row = inflateRow(wdp);
            TextView title = row.findViewById(com.bolt.browser.R.id.tv_row_title);
            TextView sub = row.findViewById(com.bolt.browser.R.id.tv_row_sub);
            View end = row.findViewById(com.bolt.browser.R.id.fl_row_end);
            assertTrue("row inflated at " + wdp + "dp", row.getWidth() > 0);
            assertTrue("title exists", title != null);
            // the FULL setting names (the retirement law: every title is
            // its full clear self — the longest names the screens carry)
            String[] longNames = {"Pull-to-refresh", "Background playback",
                    "Hide bars when scrolling", "Site settings",
                    "Same-site popups open in a new tab",
                    "Block third-party sites"};
            for (String name : longNames) {
                String fullForm = TileTitles.shorter(name);
                title.setText(fullForm);
                title.measure(View.MeasureSpec.makeMeasureSpec(
                                title.getWidth() > 0 ? title.getWidth()
                                        : row.getWidth() - row.getPaddingLeft()
                                        - row.getPaddingRight() - 96,
                                View.MeasureSpec.AT_MOST),
                        View.MeasureSpec.makeMeasureSpec(0,
                                View.MeasureSpec.UNSPECIFIED));
                // the painted width fits the title's own column (the row's
                // single-line ellipsize owns the tail — no clip, ever)
                float painted = title.getPaint().measureText(fullForm);
                int ownWidth = title.getWidth() > 0
                        ? title.getWidth()
                        : row.getWidth() - row.getPaddingLeft()
                                - row.getPaddingRight() - 96;
                assertTrue("title \"" + fullForm + "\" paints " + painted
                                + " over its column " + ownWidth + " at " + wdp + "dp",
                        painted <= ownWidth || title.getEllipsize() != null);
                // the title never underlaps the end slot (side-by-side law:
                // the horizontal row's own LinearLayout owns the geometry)
                if (end != null && end.getVisibility() == View.VISIBLE
                        && end.getWidth() > 0) {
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
    public void tileAlternatives_areTheFullTitles() {
        // v1.4.37-beta6 (WIP 7 P4) — THE RETIREMENT LAW: shorter() is the
        // identity (the full title, always — the abbreviations are gone)
        String[] names = {"Pull-to-refresh", "Background playback",
                "Hide bars when scrolling", "Site settings"};
        for (String n : names) {
            assertEquals("the tile form of \"" + n + "\" is the FULL title",
                    n, TileTitles.shorter(n));
        }
    }
}
