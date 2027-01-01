package com.bolt.browser.ui;

import android.app.Dialog;
import android.text.TextUtils;
import android.view.View;
import android.view.ViewGroup;
import android.widget.Button;
import android.widget.LinearLayout;
import android.widget.TextView;

import org.junit.Test;
import org.junit.runner.RunWith;
import org.robolectric.Robolectric;
import org.robolectric.RobolectricTestRunner;
import org.robolectric.annotation.Config;
import org.robolectric.shadows.ShadowDialog;

import java.util.ArrayList;
import java.util.List;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertNotNull;
import static org.junit.Assert.assertTrue;

/**
 * v1.4.37-beta112 (P2) — THE VOICE-SHEET ROW LAYOUT LAW.
 *
 * The beta111 corpse (the owner's screenshot): every engine row put the
 * weighted label + Local badge + THREE ~100dp quiet buttons on ONE
 * horizontal sheetRow — the label measured to ~0 width and wrapped
 * VERTICALLY (single letters stacked down the left edge). The fix is the
 * VERTICAL ENGINE BLOCK: [label | badge] over [Download | Use | Delete] at
 * equal thirds — the label owns its own line, so the collapse is
 * structurally impossible. This test walks the REAL sheet (showVoiceModels
 * under Robolectric) and pins that law on every engine row.
 */
@RunWith(RobolectricTestRunner.class)
@Config(sdk = 34)
public class VoiceSheetRowsTest {

    private static void collect(View v, List<TextView> labels) {
        if (v instanceof TextView) {
            TextView t = (TextView) v;
            // v1.4.37-beta113 (P2): match the ENGINE-ROW state marker (the
            // sheet's intro note also carries " MB " now and is not a row).
            // v1.4.37-beta117 re-point (zai-2 P3, dated): the SIZE moved out
            // of the label into its own split line (the owner's (d) order —
            // the row never sums the archive + cache into one number), so
            // the marker is the state tag alone: "(active|unused|on demand)"
            // (the intro note + the split line carry none of them).
            if (!(v instanceof Button) && String.valueOf(t.getText()).matches(
                    "(?s).*\\((active|unused|on demand)\\).*"))
                labels.add(t);
        }
        if (v instanceof ViewGroup) {
            ViewGroup g = (ViewGroup) v;
            for (int i = 0; i < g.getChildCount(); i++) collect(g.getChildAt(i), labels);
        }
    }

    @Test
    public void everyEngineRow_isATwoLineCard_theLabelOwnsItsLine() {
        SettingsItemsActivity a = Robolectric.buildActivity(SettingsItemsActivity.class)
                .setup().get();
        a.showVoiceModels();
        Dialog d = ShadowDialog.getLatestDialog();
        assertNotNull("the voice models sheet shows", d);
        List<TextView> labels = new ArrayList<>();
        collect(d.getWindow().getDecorView(), labels);
        // v1.4.37-beta113 (P2): the moonshine engines are retired — the
        // sheet carries TinyASR + the System speech tier only.
        assertTrue("every engine label renders (>=2): " + labels.size(), labels.size() >= 2);
        for (TextView lab : labels) {
            assertTrue("the label ellipsizes horizontally (never a vertical wrap)",
                    lab.getEllipsize() == TextUtils.TruncateAt.END);
            assertTrue("the label may wrap at most 2 lines", lab.getMaxLines() <= 2);
            ViewGroup line = (ViewGroup) lab.getParent();
            LinearLayout.LayoutParams lp = (LinearLayout.LayoutParams) lab.getLayoutParams();
            assertTrue("the label is the weighted child of its own line",
                    lp.width == 0 && lp.weight >= 1f);
            assertTrue("the label line carries at most the badge beside it",
                    line.getChildCount() <= 2);
            ViewGroup block = (ViewGroup) line.getParent();
            // v1.4.37-beta117 re-point (zai-2 P3, dated): the TinyASR card is
            // THREE lines now — the label line, the honest split line (the
            // sizes never summed again), then the action line; the System
            // tier keeps its two-line card (0 MB — nothing to split).
            boolean isTiny = String.valueOf(lab.getText()).startsWith("TinyASR");
            if (isTiny) {
                assertEquals("the TinyASR row is the three-line card (label + split + actions)", 3, block.getChildCount());
                assertTrue("the split line names the honest three-way sizes",
                        String.valueOf(((TextView) block.getChildAt(1)).getText()).contains("Download/BoltVoice"));
            } else {
                assertEquals("the System row keeps its two-line card (nothing to split)", 2, block.getChildCount());
            }
            View actionLine = block.getChildAt(isTiny ? 2 : 1);
            if (actionLine instanceof LinearLayout) {
                // v1.4.37-beta117 re-point (zai-2 P3.3, dated): the owner's
                // Image A order supersedes the equal-thirds law — the pills
                // size to content (WRAP_CONTENT + single-line: no label ever
                // wraps mid-word, none starves another).
                LinearLayout btns = (LinearLayout) actionLine;
                for (int i = 0; i < btns.getChildCount(); i++) {
                    LinearLayout.LayoutParams blp =
                            (LinearLayout.LayoutParams) btns.getChildAt(i).getLayoutParams();
                    assertTrue("every action button sizes to its label (the beta117 no-wrap law)",
                            blp.width == LinearLayout.LayoutParams.WRAP_CONTENT);
                }
            } else {
                assertTrue("a single-action row (the online tier) is full-width on its own line",
                        actionLine instanceof Button
                                && actionLine.getLayoutParams().width == ViewGroup.LayoutParams.MATCH_PARENT);
            }
        }
    }
}
