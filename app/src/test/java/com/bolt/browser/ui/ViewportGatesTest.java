package com.bolt.browser.ui;

import android.webkit.WebView;
import android.webkit.WebViewClient;

import org.junit.Test;
import org.junit.runner.RunWith;
import org.robolectric.Robolectric;
import org.robolectric.annotation.Config;

import com.bolt.browser.core.Tab;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertNotNull;
import static org.junit.Assert.assertTrue;

/**
 * v1.4.35 — THE DESKTOP-VIEWPORT + PER-DOCUMENT GATE PROBES (V4 law).
 * Drives the REAL BoltClient callbacks and reads the REAL injection
 * counter (docInj — every evalInj call, the perf-nav line's own source):
 *   - a DESKTOP-UA commit evaluates the viewport sweep ONCE per document
 *     (the P5 corpse: the phone-width layout on a desktop-flagged page);
 *   - a mobile-UA commit evaluates NONE (the pages' own viewport rules);
 *   - a SECOND commit event on the SAME document (every SPA event) adds
 *     ZERO evals — the per-document token gates the sweep;
 *   - the finish path's media-settings eval runs ONCE per document (the
 *     185B corpse): a second onPageFinished on the same document adds
 *     nothing; the next onPageStarted re-arms it.
 */
@RunWith(org.robolectric.RobolectricTestRunner.class)
@Config(sdk = 34)
public class ViewportGatesTest {

    private BrowserActivity a;
    private Tab t;

    private void setup(String ua) {
        a = Robolectric.buildActivity(BrowserActivity.class).setup().get();
        Tab tab = new Tab();
        tab.url = "https://chat.example.com/room";
        tab.isHome = false;
        a.tm.addTab(tab);
        a.showTab(a.tm.tabs.indexOf(tab));
        t = a.activeTab();
        assertNotNull(t.web);
        if (ua != null) {
            t.web.getSettings().setUserAgentString(ua);
        }
    }

    private WebViewClient client() {
        return t.web.getWebViewClient();
    }

    private static final String DESKTOP_UA =
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
            + "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36";
    private static final String MOBILE_UA =
            "Mozilla/5.0 (Linux; Android 13; RMX2020) AppleWebKit/537.36 "
            + "(KHTML, like Gecko) Chrome/124.0.0.0 Mobile Safari/537.36";

    @Test
    public void desktopCommit_sweepsViewportOncePerDocument() {
        setup(null);
        // the DESKTOP FLAG is the user-facing input (the page-menu chip):
        // the UA heal computes the desktop UA from it and writes it — the
        // committed identity is what the sweep reads (a UA injected into
        // the settings directly would be healed back to the default).
        // site prefs ride the BASE domain (the v1.3.87 law — a flag set
        // on the full host silently does nothing)
        a.prefs.setSite("example.com", "desktop", true);
        client().onPageStarted(t.web, "https://chat.example.com/room", null);
        assertTrue("the heal put the desktop UA on the view",
                t.web.getSettings().getUserAgentString().contains("Windows NT"));
        int before = a.docInj;
        client().onPageCommitVisible(t.web, "https://chat.example.com/room");
        int after = a.docInj;
        assertTrue("the desktop commit evaluated the viewport sweep (docInj "
                + before + " -> " + after + ")", after > before);
        // the SPA twin: the SAME document commits again — every gate holds
        int mid = a.docInj;
        client().onPageCommitVisible(t.web, "https://chat.example.com/room");
        assertEquals("a second commit on the SAME document adds ZERO evals "
                + "(the per-document token)", mid, a.docInj);
    }

    @Test
    public void mobileCommit_neverSweeps() {
        setup(null);   // the default (mobile) UA — no site flags
        client().onPageStarted(t.web, "https://chat.example.com/room", null);
        int before = a.docInj;
        client().onPageCommitVisible(t.web, "https://chat.example.com/room");
        assertEquals("a mobile-UA commit adds no viewport eval (the page's "
                + "own rules)", before, a.docInj);
    }

    @Test
    public void mediaEval_oncePerDocument() {
        setup(null);
        client().onPageStarted(t.web, "https://chat.example.com/room", null);
        int before = a.docInj;
        client().onPageFinished(t.web, "https://chat.example.com/room");
        int after = a.docInj;
        assertTrue("the first finish pays the media-settings eval (the SPA "
                + "navigations reset them)", after > before);
        int mid = a.docInj;
        // the SPA twin: the SAME document finishes again (a pushState hop)
        client().onPageFinished(t.web, "https://chat.example.com/room2");
        assertEquals("a second finish on the SAME document adds ZERO "
                + "media evals (the 185B corpse)", mid, a.docInj);
        // the NEXT document re-arms every gate
        client().onPageStarted(t.web, "https://chat.example.com/next", null);
        int pre2 = a.docInj;
        client().onPageFinished(t.web, "https://chat.example.com/next");
        assertTrue("a NEW document pays the media eval again (the per-"
                + "document reset)", a.docInj > pre2);
    }

    @Test
    public void darkCommitPass_oncePerDocument() {
        // the dark chain rides siteDarkNow — force the site dark for the
        // probe window (the per-site override). The chain's observable:
        // the diag's "dark commit-pass" line (the v1.4.18 breadcrumb —
        // the chain's eval itself rides the raw evaluateJavascript, so
        // the breadcrumb IS the evidence channel).
        // v1.4.37-beta72 (T1) — the engine pin: the native darkener is the
        // DEFAULT now, and under it the E1 cascade stands down (no
        // commit-pass breadcrumb at all); this test measures the CLASSIC
        // engine's own per-document law, so the engine pins to E1 here.
        setup(null);
        // pin the ambient dark pref OFF (Robolectric's night mode must not
        // run the chain for us — the probe measures the SITE flag)
        a.prefs.set("webDark", false);
        a.prefs.set("darkEngineE2", false);
        a.prefs.setSite("example.com", "dark", true);
        client().onPageStarted(t.web, "https://chat.example.com/room", null);
        diagClear();
        client().onPageCommitVisible(t.web, "https://chat.example.com/room");
        assertTrue("the dark commit-pass ran for the document (the diag "
                + "breadcrumb)", diagCount("dark commit-pass") >= 1);
        diagClear();
        client().onPageCommitVisible(t.web, "https://chat.example.com/room");
        assertEquals("a second dark commit on the SAME document NEVER "
                + "re-runs the chain (the per-document token — the Gmail "
                + "inj ladder is dead)", 0, diagCount("dark commit-pass"));
        a.prefs.setSite("example.com", "dark", false);
        a.prefs.set("webDark", false);
        a.prefs.set("darkEngineE2", true);
    }

    @Test
    public void darkCommitPass_nativeDefault() {
        // v1.4.37-beta72 (T1) — THE PROMOTION'S own pin: under the NATIVE
        // default the commit door rides the E2 branch — the allowed-bit
        // re-assert + the per-host 'dark e2' diag line + the
        // verdict-learning leg — and the E1 cascade's "dark commit-pass"
        // breadcrumb NEVER fires (the paint is native; the Classic
        // chain's own per-document law rides the engine-pinned test
        // above).
        setup(null);
        a.prefs.set("webDark", false);
        a.prefs.set("darkEngineE2", true);
        a.prefs.setSite("example.com", "dark", true);
        client().onPageStarted(t.web, "https://chat.example.com/room", null);
        diagClear();
        client().onPageCommitVisible(t.web, "https://chat.example.com/room");
        assertTrue("the E2 diag line fired for the host under the default "
                + "engine (the allowed-bit re-assert's own breadcrumb)",
                diagCount("dark e2 host=chat.example.com engine=algdark") >= 1);
        assertEquals("the E1 chain's commit-pass breadcrumb NEVER fires "
                + "under the native default (the cascade stood down)",
                0, diagCount("dark commit-pass"));
        diagClear();
        client().onPageCommitVisible(t.web, "https://chat.example.com/room");
        assertEquals("the E2 line fires ONCE per host per session (the "
                + "dedupe law)", 0, diagCount("dark e2 host="));
        assertEquals("the second commit stays cascade-free under the "
                + "native default too", 0, diagCount("dark commit-pass"));
        a.prefs.setSite("example.com", "dark", false);
        a.prefs.set("webDark", false);
    }

    /** reflect Diag's pending buffer (the evidence channel). */
    private static java.util.ArrayDeque<String> pending() {
        try {
            java.lang.reflect.Field f = com.bolt.browser.util.Diag.class
                    .getDeclaredField("PENDING");
            f.setAccessible(true);
            return (java.util.ArrayDeque<String>) f.get(null);
        } catch (Throwable e) {
            throw new AssertionError("Diag.PENDING: " + e);
        }
    }

    private static void diagClear() {
        synchronized (pending()) { pending().clear(); }
    }

    private static int diagCount(String needle) {
        int n = 0;
        synchronized (pending()) {
            for (String l : pending()) if (l.contains(needle)) n++;
        }
        return n;
    }
}
