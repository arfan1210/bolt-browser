package com.bolt.browser.util;

import android.content.Context;
import android.webkit.WebView;

import java.lang.ref.WeakReference;
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Deque;
import java.util.List;

/**
 * v1.4.37-beta19 (P4) — THE DEVTOOLS LOG (the maintainer's ask: "the
 * inspect element is not what I wanted. I want the proper console,
 * network etc. interface that is available in desktop chrome").
 *
 * A process-wide, strictly bounded record of what the browser engine is
 * doing, for the DevTools surface (Console / Network tabs):
 *
 *  - CONSOLE: BoltChrome.onConsoleMessage feeds every page log/warn/error
 *    (uncaught exceptions arrive here as level-error rows) + the eval
 *    prompt's own results.
 *  - NETWORK: the main client's shouldInterceptRequest records every
 *    http(s) request with its FILTER VERDICT (allow / block / the
 *    neutered redirect kind) — the desktop Network panel's ask, at the
 *    fidelity the WebView surface can honestly give (no headers, no
 *    bodies — those never leave the network stack).
 *
 * THE BOUNDS: rings (console 500, network 600) — old entries fall off
 * the front, the memory is flat. THE DISCIPLINE: this is a DEVELOPER
 * surface the user opens on purpose — it is NOT the Diag channel (the
 * no-secret-diag law rides Diag lines, toasts and release reports;
 * DevTools shows the developer the page's own traffic, like desktop
 * Chrome does). The popup consent children still never log (their
 * chrome client forwards nothing — that law is untouched).
 *
 * THE LIVE TARGET: the bound WebView (the shown tab) — the Console's
 * eval prompt and the Elements door run against it. A weak reference:
 * the browser activity outlives the DevTools screen, but a destroyed
 * process never leaks one through here.
 */
public final class DevLog {

    /** the console levels (Chromium's ConsoleMessage.MessageLevel order). */
    public static final int LOG = 0, WARNING = 1, ERROR = 2, DEBUG = 3;

    /** one console row. */
    public static final class Con {
        public final int level;
        public final String msg;       // the message (bounded below)
        public final String src;       // source file (as the page names it)
        public final int line;
        public final long at;          // SystemClock-style ms
        Con(int level, String msg, String src, int line, long at) {
            this.level = level; this.msg = msg; this.src = src;
            this.line = line; this.at = at;
        }
    }

    /** one network row. */
    public static final class Net {
        public final String url;       // the full request URL
        public final String type;      // DOCUMENT/SCRIPT/IMAGE/... (our inference)
        public final String verdict;   // "allow" | "block" | "redirect:kind"
        public final long at;
        Net(String url, String type, String verdict, long at) {
            this.url = url; this.type = type; this.verdict = verdict; this.at = at;
        }
        public boolean blocked() { return !verdict.equals("allow"); }
    }

    private static final int CON_MAX = 500, NET_MAX = 600, PICK_MAX = 40;
    private static final int MSG_MAX = 600;   // a log line's hard bound

    private static final Deque<Con> con = new ArrayDeque<>();
    private static final Deque<Net> net = new ArrayDeque<>();
    private static final Deque<String[]> picks = new ArrayDeque<>();

    /** the Elements door's flag: set by DevTools' Pick button, consumed
     *  by the browser at onResume (the inspector arms on the live page). */
    private static volatile boolean pendingPick = false;

    /** the live listener (the open DevTools screen); never a list — one
     *  surface, one refresh door. */
    private static volatile Runnable listener;

    /** the bound (shown) WebView — the eval target. */
    private static volatile WeakReference<WebView> live = new WeakReference<>(null);

    private DevLog() {}

    /** bind the shown tab's WebView (the console's eval + elements door). */
    public static void bind(WebView w) {
        live = new WeakReference<>(w);
    }

    /** the bound WebView (or null). */
    public static WebView liveWeb() {
        try {
            WebView w = live.get();
            return w != null ? w : null;
        } catch (Throwable t) {
            return null;
        }
    }

    /** record a console message (called from the chrome client's IO-safe
     *  callback; synchronized — the rings are shared). */
    public static synchronized void console(int level, String msg,
                                            String src, int line) {
        if (msg == null) return;
        if (msg.length() > MSG_MAX) msg = msg.substring(0, MSG_MAX) + "…";
        con.addLast(new Con(level, msg, src == null ? "" : src, line,
                System.currentTimeMillis()));
        while (con.size() > CON_MAX) con.removeFirst();
        fire();
    }

    /** record a network request + its filter verdict. */
    public static synchronized void net(String url, String type, String verdict) {
        if (url == null) return;
        net.addLast(new Net(url, type, verdict, System.currentTimeMillis()));
        while (net.size() > NET_MAX) net.removeFirst();
        fire();
    }

    /** the snapshot (oldest first, newest last). */
    public static synchronized List<Con> console() {
        return new ArrayList<>(con);
    }

    /** the snapshot (oldest first, newest last). */
    public static synchronized List<Net> network() {
        return new ArrayList<>(net);
    }

    public static synchronized void clearConsole() { con.clear(); fire(); }
    public static synchronized void clearNetwork() { net.clear(); fire(); }

    /** record a picked element (the inspector's report: selector, tag,
     *  class string, w, h, text — all bounded at the call site). */
    public static synchronized void pick(String... fields) {
        if (fields == null || fields.length < 6) return;
        picks.addLast(fields.clone());
        while (picks.size() > PICK_MAX) picks.removeFirst();
        fire();
    }

    /** the Elements tab's history (newest last). */
    public static synchronized List<String[]> picks() {
        return new ArrayList<>(picks);
    }

    /** arm the pick request (DevTools' button) — the browser consumes it. */
    public static void takePick() { pendingPick = true; }

    /** the browser's consume (one shot). */
    public static boolean consumePick() {
        if (!pendingPick) return false;
        pendingPick = false;
        return true;
    }

    /** the live-refresh door (the DevTools screen's re-render). */
    public static void listen(Runnable r) { listener = r; }

    private static final android.os.Handler MAIN =
            new android.os.Handler(android.os.Looper.getMainLooper());

    /** v1.4.37-beta21 (P4, serial audit) — THE MAIN-THREAD HOP: the network
     *  feed fires from shouldInterceptRequest, which Chromium always runs
     *  on a background IO thread — the old fire() ran the DevTools
     *  re-render listener RIGHT THERE (view mutations off main:
     *  CalledFromWrongThreadException swallowed by the catch, the Network
     *  panel frozen blank, and a rare two-thread render race into the
     *  view list). The listener now rides the main looper; the IO thread
     *  only posts. */
    private static void fire() {
        Runnable r = listener;
        if (r != null) try { MAIN.post(r); } catch (Throwable ignored) {}
    }

    /** the console level's short tag (the row's colored dot label). */
    public static String levelTag(int level) {
        switch (level) {
            case WARNING: return "W";
            case ERROR: return "E";
            case DEBUG: return "D";
            default: return "I";
        }
    }

    /** a compact stamp for the row (mm:ss). */
    public static String stamp(long atMs) {
        long s = (atMs / 1000L) % 60L, m = (atMs / 60000L) % 60L;
        return String.format(java.util.Locale.US, "%02d:%02d", m, s);
    }
}
