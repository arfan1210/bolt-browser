package com.bolt.browser.ui;

import android.view.ViewGroup;
import android.webkit.WebView;
import android.webkit.WebViewClient;

import org.junit.Test;
import org.junit.runner.RunWith;
import org.robolectric.Robolectric;
import org.robolectric.annotation.Config;
import org.robolectric.shadows.ShadowImageView;

import com.bolt.browser.R;
import com.bolt.browser.core.Tab;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertNotNull;
import static org.junit.Assert.assertTrue;
import static org.junit.Assert.assertFalse;

/**
 * v1.4.35 — THE RELOAD-TO-X PROBES (V4 law: behavior, not source pins).
 * Drives the REAL BrowserActivity with a REAL (Robolectric) WebView and the
 * REAL BoltClient callbacks:
 *   - onPageStarted flips the toolbar button into the X (ic_close) and
 *     raises the tab's loadingNow flag;
 *   - the X click STOPS the load (the loading flag clears, the icon
 *     returns to the reload arrows, the stall watchdog disarms);
 *   - onPageFinished retires the X;
 *   - a MAIN-FRAME onReceivedError surfaces the NATIVE error overlay (a
     * Retry button ON the content pane — the v1.4.19 shape) and clears the
 *     loading state;
 *   - the stall watchdog's overlay leg surfaces the same overlay (the
 *     watchdog fires through the real Handler/looper clock).
 */
@RunWith(org.robolectric.RobolectricTestRunner.class)
@Config(sdk = 34)
public class ReloadStopTest {

    private BrowserActivity a;
    private Tab t;

    private void setup() {
        a = Robolectric.buildActivity(BrowserActivity.class).setup().get();
        assertNotNull(a);
        Tab tab = new Tab();
        tab.url = "https://example.com/page";
        tab.isHome = false;
        a.tm.addTab(tab);
        a.showTab(a.tm.tabs.indexOf(tab));
        t = a.activeTab();
        assertNotNull("the web tab attached with a real WebView", t.web);
    }

    private int reloadIcon() {
        return org.robolectric.Shadows.shadowOf(a.btnReload).getImageResource();
    }

    private WebViewClient client() {
        return t.web.getWebViewClient();
    }

    @Test
    public void loading_turnsReloadIntoX_andTapStops() {
        setup();
        // the idle toolbar is the reload arrows
        assertEquals(R.drawable.ic_reload, reloadIcon());
        assertFalse(t.loadingNow);

        // a navigation starts through the REAL client callback
        client().onPageStarted(t.web, "https://example.com/page", null);
        assertTrue("loadingNow raised by onPageStarted", t.loadingNow);
        assertEquals("the button IS the X while loading",
                R.drawable.ic_close, reloadIcon());

        // the X tap: the loading branch — the flag clears, the icon
        // returns, the watchdog is disarmed (stallRunnable null)
        a.btnReload.performClick();
        assertFalse("the tap cleared the loading state", t.loadingNow);
        assertEquals("the button is the reload arrows again",
                R.drawable.ic_reload, reloadIcon());
    }

    @Test
    public void finished_retiresTheX() {
        setup();
        client().onPageStarted(t.web, "https://example.com/page", null);
        assertEquals(R.drawable.ic_close, reloadIcon());
        client().onPageFinished(t.web, "https://example.com/page");
        assertFalse("finished clears the loading state", t.loadingNow);
        assertEquals(R.drawable.ic_reload, reloadIcon());
    }

    @Test
    public void mainFrameError_surfacesTheNativeOverlay() {
        setup();
        client().onPageStarted(t.web, "https://example.com/page", null);
        assertTrue(t.loadingNow);
        int before = ((ViewGroup) a.flContent).getChildCount();
        // the v1.4.19 String-form callback — the main frame IS failing
        client().onReceivedError(t.web, -1, "net::ERR_INTERNET_DISCONNECTED",
                "https://example.com/page");
        int after = ((ViewGroup) a.flContent).getChildCount();
        assertTrue("the error overlay was added to the content pane",
                after == before + 1);
        assertNotNull("the tab records the error target (Retry's url)",
                t.errUrl);
        assertTrue(t.errUrl.startsWith("http"));
        assertFalse("the error ends the loading state", t.loadingNow);
        assertEquals("the overlay retires the X", R.drawable.ic_reload,
                reloadIcon());
    }

    @Test
    public void stalledLoad_watchdogFiresRetryThenOverlay() {
        setup();
        client().onPageStarted(t.web, "https://example.com/slow", null);
        assertTrue(t.loadingNow);
        // advance the main-looper clock past the 25 s arm
        org.robolectric.Robolectric.idleMainLooper(26000);
        // fire #1 = the ONE bounded retry: stopLoading + reload — the
        // loading state stays (the retried load is still in flight here,
        // since no real engine answers reload under Robolectric)
        assertTrue("still loading under the retry", t.loadingNow);
        // arm again (the retried load's own onPageStarted on a real
        // engine) — the SECOND firing must surface the overlay
        client().onPageStarted(t.web, "https://example.com/slow", null);
        org.robolectric.Robolectric.idleMainLooper(26000);
        assertTrue("the second stall firing surfaces the overlay (a Retry "
                + "button ON the content pane)", retryOverlayUp());
        assertFalse("the overlay clears the loading state", t.loadingNow);
    }

    @Test
    public void manualStop_disarmsTheWatchdog() {
        setup();
        client().onPageStarted(t.web, "https://example.com/slow2", null);
        assertTrue(t.loadingNow);
        // the user taps the X — the watchdog must never fire under a
        // manually stopped load
        a.btnReload.performClick();
        org.robolectric.Robolectric.idleMainLooper(30000);
        assertNullWatchdog();
        assertFalse(t.loadingNow);
    }

    /** the error overlay is up iff the content pane carries a Retry
     *  button (the overlay's own affordance — the honest probe). */
    private boolean retryOverlayUp() {
        ViewGroup pane = (ViewGroup) a.flContent;
        for (int i = 0; i < pane.getChildCount(); i++) {
            android.view.View v = pane.getChildAt(i);
            if (v instanceof ViewGroup) {
                ViewGroup g = (ViewGroup) v;
                for (int j = 0; j < g.getChildCount(); j++) {
                    android.view.View c = g.getChildAt(j);
                    if (c instanceof android.widget.Button
                            && "Retry".equals(((android.widget.Button) c)
                                    .getText().toString())) {
                        return true;
                    }
                }
            }
        }
        return false;
    }

    /** the watchdog is disarmed iff its pending runnable is gone. */
    private void assertNullWatchdog() {
        try {
            java.lang.reflect.Field f = BrowserActivity.class
                    .getDeclaredField("stallRunnable");
            f.setAccessible(true);
            assertTrue("the watchdog runnable is cancelled",
                    f.get(a) == null);
        } catch (Throwable e) {
            throw new AssertionError("stallRunnable reflection: " + e);
        }
    }
}
