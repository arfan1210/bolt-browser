package com.bolt.browser.util;

import org.junit.Test;
import org.junit.runner.RunWith;
import org.robolectric.RobolectricTestRunner;
import org.robolectric.annotation.Config;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertTrue;

/**
 * v1.4.37-beta2 (P4/P5/P6) — the gesture decision classes' tables.
 *
 * P4 SwipeNav: the toolbar page-layer slide (the existing v1.3.37
 * gesture, upgraded). ViewPager semantics kept (finger LEFT = NEXT);
 * the vertical slop disarms before ownership (a page scroll never
 * commits); the decisive fling commits under the px threshold.
 * P5 EdgeNav: the edge peek (the existing v1.3.36 gesture, upgraded) —
 * the selection veto, the correct-side law, the parallax factor.
 * P6 PtrGate: the pull-to-refresh arm table (the existing v1.3.35
 * feature + the NEW selection gate).
 * P3 ParkGate: the blank-park decision (the media-carry exception).
 * P8 HitTestGate: the long-press row set (the resolution law).
 */
@RunWith(RobolectricTestRunner.class)
@Config(sdk = 34)
public class GestureGatesTest {

    // ---------------- P4 SwipeNav ----------------

    @Test
    public void swipeNav_pagerSemantics() {
        // finger LEFT (dx<0) -> NEXT; finger RIGHT (dx>0) -> PREV (the
        // v1.3.47 pill law, kept)
        assertEquals(SwipeNav.NEXT, SwipeNav.decide(-200f, 0f, 0f, 140f, 40f));
        assertEquals(SwipeNav.PREV, SwipeNav.decide(200f, 0f, 0f, 140f, 40f));
    }

    @Test
    public void swipeNav_underThreshold_springsBack() {
        assertEquals(SwipeNav.NONE, SwipeNav.decide(100f, 0f, 0f, 140f, 40f));
        // a decisive fling commits under the px threshold
        assertEquals(SwipeNav.NEXT, SwipeNav.decide(-60f, 0f, -2200f, 140f, 40f));
    }

    @Test
    public void swipeNav_verticalSlop_cancels() {
        assertEquals(SwipeNav.CANCEL, SwipeNav.decide(-60f, -120f, 0f, 140f, 40f));
        assertTrue(SwipeNav.isVertical(-60f, -120f, 40f));
        assertFalse(SwipeNav.isVertical(-120f, -60f, 40f));
    }

    @Test
    public void swipeNav_fractionClamps() {
        assertEquals(0.5f, SwipeNav.fraction(500f, 1000f), 0.001f);
        assertEquals(1f, SwipeNav.fraction(2000f, 1000f), 0.001f);
    }

    // ---------------- P5 EdgeNav ----------------

    @Test
    public void edgeNav_sidesCommit() {
        assertEquals(EdgeNav.BACK, EdgeNav.decide(true, 100f, 0f, 0f, 60f, 40f));
        assertEquals(EdgeNav.FORWARD, EdgeNav.decide(false, -100f, 0f, 0f, 60f, 40f));
        // the WRONG side never commits (a left-edge drag leftward)
        assertEquals(EdgeNav.NONE, EdgeNav.decide(true, -100f, 0f, 0f, 60f, 40f));
    }

    @Test
    public void edgeNav_selectionVeto() {
        assertTrue(EdgeNav.selectionActive(true, false));
        assertTrue(EdgeNav.selectionActive(false, true));
        assertFalse(EdgeNav.selectionActive(false, false));
    }

    @Test
    public void edgeNav_parallax() {
        // the content rides 0.6x of the fraction (the peek law)
        assertEquals(360f, EdgeNav.contentFactor(600f, 1000f), 0.01f);
        assertEquals(0.6f, EdgeNav.fraction(600f, 1000f), 0.001f);
    }

    // ---------------- P6 PtrGate ----------------

    @Test
    public void ptrGate_armsOnlyClean() {
        assertTrue(PtrGate.arm(true, false, false, false, false));
        assertFalse("home never pulls", PtrGate.arm(true, true, false, false, false));
        assertFalse("a live refresh never re-arms",
                PtrGate.arm(true, false, true, false, false));
        assertFalse("THE NEW GATE: a selection ActionMode never refreshes",
                PtrGate.arm(true, false, false, true, false));
        assertFalse("the content consumed the dy — not the top",
                PtrGate.arm(true, false, false, false, true));
        assertFalse("the pref is off", PtrGate.arm(false, false, false, false, false));
    }

    // ---------------- P3 ParkGate ----------------

    @Test
    public void parkGate_mediaCarryException() {
        assertEquals(ParkGate.BLANK, ParkGate.decide(true, false, false, false));
        assertEquals(ParkGate.MEDIA_CARRY, ParkGate.decide(true, true, false, false));
        assertEquals(ParkGate.MEDIA_CARRY, ParkGate.decide(true, false, true, false));
        assertEquals("the per-site block parks blank even with media",
                ParkGate.BLANK, ParkGate.decide(true, true, true, true));
        assertEquals("bgPlay off parks blank",
                ParkGate.BLANK, ParkGate.decide(false, true, false, false));
    }

    // ---------------- P8 HitTestGate ----------------

    @Test
    public void hitTestGate_rows() {
        assertEquals(HitTestGate.NONE, HitTestGate.decide(0, "https://a.example"));
        assertEquals(HitTestGate.NONE, HitTestGate.decide(4, null));
        assertEquals(HitTestGate.NONE, HitTestGate.decide(4, "javascript:void(0)"));
        assertEquals(HitTestGate.LINK, HitTestGate.decide(4, "https://example.edu/a"));
        assertEquals(HitTestGate.IMAGE, HitTestGate.decide(5, "https://example.edu/i.png"));
        assertEquals(HitTestGate.IMAGE, HitTestGate.decide(8, "https://example.edu/i.png"));
        assertEquals(HitTestGate.NONE, HitTestGate.decide(5, "https://example.edu/i.png".replace("https", "ftp")));
    }

    @Test
    public void hitTestGate_resolvableLaw() {
        assertTrue(HitTestGate.isResolvable("https://example.edu/a"));
        assertFalse("a javascript: wrapper never reaches copy/share",
                HitTestGate.isResolvable("javascript:void(0)"));
        assertFalse(HitTestGate.isResolvable(null));
    }
}
