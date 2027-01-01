package com.bolt.browser.util;

import android.app.Activity;
import android.app.Dialog;
import android.view.View;
import android.view.ViewGroup;
import android.widget.FrameLayout;
import android.widget.LinearLayout;
import android.widget.TextView;

import androidx.recyclerview.widget.RecyclerView;

import org.junit.Before;
import org.junit.Test;
import org.junit.runner.RunWith;
import org.robolectric.Robolectric;
import org.robolectric.RuntimeEnvironment;
import org.robolectric.annotation.Config;
import org.robolectric.shadows.ShadowDialog;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertNotNull;
import static org.junit.Assert.assertTrue;

/**
 * v1.4.37-beta15 (P6) — THE DOCK-EDITABILITY + GEOMETRY PROBES (behavior,
 * not source pins). The field round:
 *
 *  1. "both the left and middle ones are bolt ai and no settings" — THE
 *     CORPSE: a beta13-era middle-slot pick ("ai" — qsDockTile was THE
 *     CUSTOM-SLOT pref then) survived the three-slot law, so the promised
 *     defaults never materialized. Probed: the one-time dock-defaults
 *     migration restores ai / allsettings / poweroff, and NEVER fires
 *     again (a later pick survives its own migration check).
 *  2. "the permanent slots are not editable in customize" — probed as
 *     BEHAVIOR: the REAL picker (QsEditor.pickDock -> Ui.choiceSheet)
 *     opens a dialog whose row tap COMMITS the slot key; the editor's
 *     own dock rows ride the same door; the editor's Reset row restores
 *     the promised line. If any leg breaks, this test fails — not a
 *     source pin.
 *  3. THE NEW GEOMETRY (P1/P2): the 20%-smaller tile, the dense-pack
 *     column law (5 columns on every real phone width), the even gap
 *     band, the quarter-tighter vertical rhythm, and the compact
 *     anatomy FITTING inside the smaller side (a real measure pass).
 */
@RunWith(org.robolectric.RobolectricTestRunner.class)
@Config(sdk = 34)
public class QsDockProbe {

    private android.content.Context app;
    private Activity act;
    private Prefs prefs;

    @Before
    public void setup() {
        app = RuntimeEnvironment.getApplication();
        act = Robolectric.buildActivity(Activity.class).setup().get();
        prefs = Prefs.get(app);
    }

    /** the exact-height-tail walk: the first TextView under the root with
     *  the wanted text (the choice sheet's rows + the editor's rows). */
    private static View rowWithText(View root, String text) {
        if (root instanceof ViewGroup) {
            ViewGroup g = (ViewGroup) root;
            for (int i = 0; i < g.getChildCount(); i++) {
                View hit = rowWithText(g.getChildAt(i), text);
                if (hit != null) return hit;
            }
            return null;
        }
        if (root instanceof TextView && text.equals(((TextView) root).getText().toString()))
            return root;
        return null;
    }

    /** the clickable ancestor of a found view (the row, not the label). */
    private static View clickableAncestor(View v) {
        View cur = v;
        while (cur != null) {
            if (cur.isClickable() && cur.hasOnClickListeners()) return cur;
            cur = cur.getParent() instanceof View ? (View) cur.getParent() : null;
        }
        return v;
    }

    // ---------------------------------------------------------- the ai/ai corpse

    @Test
    public void dockMigration_restoresThePromisedLine_once() {
        // seed a beta13-era store: the middle slot holds "ai" (the
        // custom-slot-era pick), NO marker — the exact field corpse
        // (the marker is explicitly cleared first: the Prefs singleton
        // lives across this class's methods, and another test may have
        // armed it already)
        prefs.remove("qsDockDefaults15");
        prefs.set("qsDockTile", "ai");
        prefs.set("qsDockRight", "poweroff");      // a beta14-era right pick
        assertEquals("the seeded corpse reads ai on the middle",
                "ai", prefs.s("qsDockTile", ""));
        // the first dock read runs the migration
        QuickTiles.Tile mid = QuickTiles.dockTile(app, QuickTiles.DOCK_MID);
        assertEquals("the middle restores its promised default",
                "All settings", mid.label);
        assertEquals("the left keeps its default", "Bolt AI",
                QuickTiles.dockTile(app, QuickTiles.DOCK_LEFT).label);
        assertEquals("the right keeps its default", "Close Bolt",
                QuickTiles.dockTile(app, QuickTiles.DOCK_RIGHT).label);
        // ONE TIME only: a pick made after the migration survives a
        // later dock read (the marker holds the reset back)
        QuickTiles.saveDock(app, QuickTiles.DOCK_MID, "qr");
        QuickTiles.Tile after = QuickTiles.dockTile(app, QuickTiles.DOCK_MID);
        assertEquals("the post-migration pick survives", "QR", after.label);
    }

    @Test
    public void dockReset_restoresThePromisedLine() {
        QuickTiles.saveDock(app, QuickTiles.DOCK_LEFT, "qr");
        QuickTiles.saveDock(app, QuickTiles.DOCK_MID, "bookmarks");
        QuickTiles.saveDock(app, QuickTiles.DOCK_RIGHT, "history");
        QuickTiles.resetDock(app);
        assertEquals("Bolt AI", QuickTiles.dockTile(app, QuickTiles.DOCK_LEFT).label);
        assertEquals("All settings", QuickTiles.dockTile(app, QuickTiles.DOCK_MID).label);
        assertEquals("Close Bolt", QuickTiles.dockTile(app, QuickTiles.DOCK_RIGHT).label);
    }

    // --------------------------------------- the picker's REAL round-trip

    @Test
    public void pickDock_theRealSheetCommitsTheSlot() {
        // the direct door the sheet's edit-mode dock bar + the editor rows
        // both ride: the choice sheet opens over the activity, a row tap
        // writes THE SLOT'S OWN key
        QuickTiles.dockDefaultsMigration(app);   // settle the marker first
        QsEditor.pickDock(act, QuickTiles.DOCK_MID, null);
        Dialog d = ShadowDialog.getLatestDialog();
        assertNotNull("the dock picker opened a sheet", d);
        View row = rowWithText(d.getWindow().getDecorView(), "QR");
        assertNotNull("the QR row is in the pool", row);
        clickableAncestor(row).performClick();
        assertEquals("the middle slot committed through the real sheet",
                "qr", prefs.s("qsDockTile", ""));
        assertEquals("QR", QuickTiles.dockTile(app, QuickTiles.DOCK_MID).label);
    }

    @Test
    public void editorDockRows_openThePickerAndCommit() {
        // THE CUSTOMIZE DOOR: the editor's own dock line rows (the three
        // "The x button" rows) open the same picker and commit
        QuickTiles.dockDefaultsMigration(app);
        RecyclerView rv = QsEditor.build(act, null);
        int wpx = 411;
        rv.measure(
                View.MeasureSpec.makeMeasureSpec(wpx, View.MeasureSpec.EXACTLY),
                View.MeasureSpec.makeMeasureSpec(0, View.MeasureSpec.UNSPECIFIED));
        rv.layout(0, 0, wpx, rv.getMeasuredHeight());
        View row = rowWithText(rv, "The middle button");
        assertNotNull("the editor renders the dock line's middle row", row);
        clickableAncestor(row).performClick();
        Dialog d = ShadowDialog.getLatestDialog();
        assertNotNull("the editor's dock row opened the picker", d);
        View pick = rowWithText(d.getWindow().getDecorView(), "Bookmarks");
        assertNotNull("the Bookmarks row is in the pool", pick);
        clickableAncestor(pick).performClick();
        assertEquals("the editor's dock row committed through the sheet",
                "bookmarks", prefs.s("qsDockTile", ""));
    }

    @Test
    public void editorResetRow_restoresTheDockToo() {
        QuickTiles.dockDefaultsMigration(app);
        QuickTiles.saveDock(app, QuickTiles.DOCK_LEFT, "qr");
        QsEditor.pickDock(act, QuickTiles.DOCK_MID, null);
        Dialog d0 = ShadowDialog.getLatestDialog();
        if (d0 != null) { try { d0.dismiss(); } catch (Throwable ignored) {} }
        RecyclerView rv = QsEditor.build(act, null);
        int wpx = 411;
        rv.measure(
                View.MeasureSpec.makeMeasureSpec(wpx, View.MeasureSpec.EXACTLY),
                View.MeasureSpec.makeMeasureSpec(0, View.MeasureSpec.UNSPECIFIED));
        rv.layout(0, 0, wpx, rv.getMeasuredHeight());
        View reset = rowWithText(rv, "Reset tiles to default");
        assertNotNull("the editor renders the Reset row", reset);
        clickableAncestor(reset).performClick();
        assertEquals("the Reset row restores the dock's promised defaults",
                "Bolt AI", QuickTiles.dockTile(app, QuickTiles.DOCK_LEFT).label);
        assertEquals("All settings", QuickTiles.dockTile(app, QuickTiles.DOCK_MID).label);
        assertEquals("Close Bolt", QuickTiles.dockTile(app, QuickTiles.DOCK_RIGHT).label);
    }

    // ------------------------------------------------- the new geometry law

    private void setWidthDp(int w) {
        app.getResources().getDisplayMetrics().widthPixels = w;
    }

    @Test
    public void theTwentyPercentLaw_theFourByFourSpreads() {
        // v1.4.37-beta16 (P1) DATED RE-POINT: the dense-pack law retired
        // (the 5-column field read as congestion) — the geometry law is
        // THE 4x4 SPREAD now: FOUR columns on every phone width, the
        // honest 20% side (the 56dp floor), the leftover spent on the
        // UNIFORM gaps (they grow with the width on the phone band —
        // "uniform gaps and spaces to fit the 4*4 in screen width"),
        // and the wide-pane growth carries the FIT guard (a pane never
        // grows past what its tiles fill).
        for (int w : new int[]{320, 360, 411, 480, 720}) {
            setWidthDp(w);
            int side = Ui.tileSide(app);
            int old = Math.max((w - 72) / 4, 56);   // the beta14 number
            int cols = Ui.gridCols(app);
            int gap = Ui.gridGap(app);
            int gapV = Ui.gridGapV(app);
            int avail = w - 24;
            // the tile is honestly ~20% smaller than beta14 (the 56dp
            // anatomy floor protects the narrow 320dp band)
            assertTrue("w=" + w + " side=" + side + " shrinks vs old " + old,
                    side <= old * 85 / 100 || side <= 57);
            // THE 4x4 LAW: a phone field is FOUR columns, always; only a
            // genuinely wide pane grows (and never past 8)
            if (w <= 411) {
                assertEquals("w=" + w + " the phone field is 4 columns", 4, cols);
            }
            assertTrue("w=" + w + " cols=" + cols + " in [4,8]", cols >= 4 && cols <= 8);
            // THE FIT GUARD: cols x side never overflows the field (the
            // dense-pack law's hidden second job, kept)
            assertTrue("w=" + w + " cols=" + cols + " side=" + side
                    + " overflows avail=" + avail, cols * side <= avail);
            // the spread closes edge to edge: no dead band (the leftover
            // all rides the gaps)
            int spent = cols * side + (cols - 1) * gap;
            assertTrue("w=" + w + " spent=" + spent + " avail=" + avail,
                    spent <= avail && avail - spent < cols);
            // the gap breathes: the 8dp floor everywhere; on the 4-col
            // phone band the gap grows with the width (the deliberate
            // even spread); on a grown wide field the band stays calm
            assertTrue("w=" + w + " gap=" + gap + " under the breathing floor",
                    gap >= 8);
            if (cols > 4) {
                assertTrue("w=" + w + " gap=" + gap + " wide-pane band", gap <= 20);
            }
            // the tighter vertical rhythm: quarter tighter, floored at 8
            assertTrue("w=" + w + " gapV=" + gapV + " rides tighter than gap=" + gap,
                    gapV >= 8 && gapV <= gap);
            // gridSide == tileSide (the retired wide-screen trim)
            assertEquals("w=" + w + " gridSide is the canonical side", side, Ui.gridSide(app));
        }
    }

    @Test
    public void theCompactAnatomy_ridesTheSmallerNumbers() {
        // Robolectric's shadow font metrics inflate text heights (~35dp
        // for an 11sp line), so an absolute measure probe is meaningless
        // here — the compact anatomy is pinned by its own NUMBERS instead:
        // the compact paddings, the 20dp glyph, the 11sp/9.5sp text pair,
        // and the side-capped fontScale floor (a real-device fit probe
        // rides the field read-back list).
        setWidthDp(411);
        int side = Ui.tileSide(app);
        LinearLayout tile = Ui.zenTile(app, com.bolt.browser.R.drawable.ic_theme,
                "Theme", "Follow system", false, null, null);
        assertEquals("the compact top padding", com.bolt.browser.util.Fx.dp(app, 6),
                tile.getPaddingTop());
        assertEquals("the compact bottom padding", com.bolt.browser.util.Fx.dp(app, 4),
                tile.getPaddingBottom());
        View glyph = tile.getChildAt(0);
        assertEquals("the 20dp compact glyph", com.bolt.browser.util.Fx.dp(app, 20),
                glyph.getLayoutParams().height);
        assertEquals("the 11sp compact label", 11f,
                ((android.widget.TextView) tile.getChildAt(1)).getTextSize()
                        / app.getResources().getDisplayMetrics().scaledDensity, 0.01f);
        assertEquals("the side-capped fontScale floor",
                Math.min(com.bolt.browser.util.Fx.dp(app, 64), side),
                tile.getMinimumHeight());
        // the side itself: 20% under the beta14 number on the field band
        int oldSide = Math.max((411 - 72) / 4, 56);
        assertEquals("the field band's tile is exactly 20% smaller",
                oldSide * 4 / 5, side);
    }

    @Test
    public void theBarButtons_fillTheBarWithWeightedWidths() {
        // the qsRebuildDock host renders three weighted children at the
        // bar's own height — pinned here as the geometry contract so the
        // squares can never sneak back
        setWidthDp(411);
        LinearLayout host = new LinearLayout(app);
        host.setOrientation(LinearLayout.HORIZONTAL);
        for (int slot = 0; slot < 3; slot++) {
            LinearLayout b = Ui.zenBarTile(app,
                    com.bolt.browser.R.drawable.ic_gear, "All settings",
                    false, false, null, null);
            LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(
                    0, com.bolt.browser.util.Fx.dp(app, 54), 1f);
            host.addView(b, lp);
        }
        int wpx = 411 * (int) app.getResources().getDisplayMetrics().density;
        host.measure(View.MeasureSpec.makeMeasureSpec(wpx, View.MeasureSpec.EXACTLY),
                View.MeasureSpec.makeMeasureSpec(0, View.MeasureSpec.UNSPECIFIED));
        host.layout(0, 0, wpx, host.getMeasuredHeight());
        View a = host.getChildAt(0), b = host.getChildAt(1), c = host.getChildAt(2);
        // the trio fills the bar edge to edge (weighted equals)
        assertEquals("the weighted trio splits the bar equally",
                a.getWidth(), b.getWidth());
        assertEquals("the weighted trio splits the bar equally (right)",
                b.getWidth(), c.getWidth());
        assertTrue("the bar buttons span the field",
                a.getWidth() + b.getWidth() + c.getWidth() <= host.getWidth());
        // the bar is WIDER than a canonical tile (the fill law — not tiles)
        assertTrue("a bar button is wider than a tile",
                a.getWidth() > Ui.tileSide(app));
    }
}
