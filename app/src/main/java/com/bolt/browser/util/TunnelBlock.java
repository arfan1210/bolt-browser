package com.bolt.browser.util;

import android.content.Context;

import androidx.webkit.ProxyConfig;
import androidx.webkit.ProxyController;
import androidx.webkit.WebViewFeature;

import com.bolt.browser.adblock.FilterEngine;

import java.io.BufferedInputStream;
import java.io.BufferedOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.io.OutputStream;
import java.net.InetSocketAddress;
import java.net.ServerSocket;
import java.net.Socket;
import java.util.concurrent.atomic.AtomicBoolean;
import java.util.concurrent.atomic.AtomicInteger;

/**
 * v1.4.37-beta24 (P1) — THE TUNNEL BLOCK (the "as strong as uBlock" round's
 * core). The field corpse this retires: FOUR straight betas (beta20-23)
 * read 3-13 percent on superadblocktest while the JVM-measured engine held
 * 74-92 percent, because a shouldInterceptRequest answer — even the
 * beta23 throwing-stream poison — can never make the page's own
 * fetch() PROMISE reject on the user's WebView build (the response
 * headers reach the renderer before the first stream read, and a
 * bare no-cors fetch resolves at headers; the probe sites count
 * "resolved" as accessible). The maintainer's verdict on the old
 * score-theater answers: "bypassing the test for a high score is
 * meaningless for me" — and the field verdict on the honest one: 13
 * percent. THE LAW NOW: the app runs a TINY LOOPBACK PROXY (bound to
 * 127.0.0.1, an ephemeral port) and routes the WebView through it with
 * androidx.webkit's ProxyController; a blocked host's CONNECT is REFUSED
 * AT THE CONNECTION LEVEL — byte-for-byte the net::ERR_* network error a
 * desktop uBlock gives the page. No web API is patched, no JS runs, no
 * timing theater: the request genuinely never completes. A refused
 * tunnel is also FASTER than today's poison (no DNS, no TLS handshake
 * against the dying ad host — the "site needs multiple refresh to load"
 * class of dead-host timeout burn shrinks with it).
 *
 * THE HONEST-LAYER LAW (how the tunnel and the interceptor split the
 * work): Chromium consults shouldInterceptRequest BEFORE the network
 * stack, so the interceptor still sees every request. The interceptor
 * now DEFERS a block to the tunnel exactly when the verdict is
 * HOST-ROOT-STABLE — the same engine asked about "https://host/" still
 * says blocked (a ||host^ rule, a plain-host list hit), so the tunnel
 * will refuse the CONNECT that follows; a PATH-shaped rule (||host/ads/)
 * only the full URL satisfies stays with the interceptor's throwing
 * stream (typed subresources still fail with the honest load error).
 * The probe-fetch class — host-root no-cors GETs, exactly the shape
 * superadblocktest and its kin fire — always lands on the refused
 * tunnel: the on-page score finally reads the ENGINE's truth.
 *
 * THE VERDICT SOURCE: the tunnel asks the SAME FilterEngine, with the
 * CONNECT host as a host-root URL, Type.OTHER, and the FOREGROUND tab's
 * page host for third-party/site scoping (a CONNECT carries no page
 * context — the approximation is honest and one-sided: while the
 * foreground site is allowlisted the tunnel pipes everything; background
 * tabs' requests are judged with the foreground's site prefs). The
 * shield master switch, the per-site adblock overrides and the adult
 * block all ride the same per-CONNECT checks.
 *
 * THE FAIL-SAFE SHAPE: an engine that is not ready PIPES (fail open —
 * an empty engine must never kill browsing); a dead accept loop
 * restarts at most twice, then the proxy override is CLEARED (the
 * interceptor's poison path resumes owning every block — beta23's
 * behavior, byte for byte); an unsupported WebView (no PROXY_OVERRIDE
 * feature) never sets an override at all and the whole class stays
 * with the interceptor. Nothing about the fallback changes browsing.
 */
public final class TunnelBlock {

    private TunnelBlock() {}

    /** the live server (null when never started or dead beyond budget). */
    private static volatile Server sServer;

    /** the override install state (the ProxyController call succeeded). */
    private static final AtomicBoolean sOverrideSet = new AtomicBoolean(false);

    /** the foreground tab's page host (the site-scoping approximation;
     *  BrowserActivity keeps it fresh on every page/switch change). */
    private static volatile String sForegroundHost = "";

    /** accept-loop deaths so far (cleared by clear(); > 2 = fail direct). */
    private static final AtomicInteger sDeaths = new AtomicInteger(0);

    /** the refuse diag dedupe (first refusal per host per session). */
    private static final java.util.Set<String> sLogged =
            java.util.Collections.synchronizedSet(new java.util.HashSet<>());

    /** v1.4.37-beta37 (P4) — THE RECENT-REFUSAL RING (the failed-nav
     *  evidence): the last 64 refused CONNECTs with their timestamps —
     *  a failed nav names the blocked resources that rode its window
     *  (the strong-default set over-blocking essential resources is a
     *  hypothesis the next field log settles: navfail blocked=N
     *  last=<hosts>). Privacy-safe: hosts only, no paths. */
    private static final java.util.ArrayDeque<long[]> sRefusedAt =
            new java.util.ArrayDeque<>(64);
    private static final java.util.ArrayDeque<String> sRefusedHost =
            new java.util.ArrayDeque<>(64);
    private static long sRefusedSeq = 0L;

    /** record one refusal into the ring (called inside refused()). */
    private static void noteRefusal(String host) {
        try {
            synchronized (sRefusedHost) {
                sRefusedSeq++;
                sRefusedAt.addLast(new long[]{sRefusedSeq, System.currentTimeMillis()});
                sRefusedHost.addLast(host == null ? "" : host);
                while (sRefusedHost.size() > 64) {
                    sRefusedHost.removeFirst();
                    sRefusedAt.removeFirst();
                }
            }
        } catch (Throwable ignored) {}
    }

    /** v1.4.37-beta37 (P4) — the refusals inside the last [windowMs] as
     *  "count last1,last2,last3" (the newest last; base domains only when
     *  the caller asks). Empty string when none — the navfail line omits
     *  the whole field then. */
    public static String refusalsIn(long windowMs) {
        try {
            long now = System.currentTimeMillis();
            java.util.ArrayList<String> hs = new java.util.ArrayList<>();
            synchronized (sRefusedHost) {
                java.util.Iterator<String> ih = sRefusedHost.descendingIterator();
                java.util.Iterator<long[]> ia = sRefusedAt.descendingIterator();
                while (ih.hasNext() && ia.hasNext()) {
                    long[] ent = ia.next();
                    String h = ih.next();
                    if (now - ent[1] <= windowMs) hs.add(h);
                    else break;
                }
            }
            if (hs.isEmpty()) return "";
            StringBuilder sb = new StringBuilder();
            sb.append(hs.size());
            int cap = Math.min(3, hs.size());
            for (int i = 0; i < cap; i++) {
                sb.append(' ').append(hs.get(i));
            }
            return sb.toString();
        } catch (Throwable t) {
            return "";
        }
    }

    // ------------------------------------------------------------ the door

    /** true when the WebView feature is present (WebView 83+; the user's
     *  158-class build carries it). */
    public static boolean available() {
        try {
            return WebViewFeature.isFeatureSupported(WebViewFeature.PROXY_OVERRIDE);
        } catch (Throwable t) {
            return false;
        }
    }

    /** true when the tunnel is up AND the override is installed — the
     *  interceptor's defer branch keys on exactly this. */
    public static boolean active() {
        Server s = sServer;
        return s != null && s.alive() && sOverrideSet.get();
    }

    /** the foreground page host (kept fresh by BrowserActivity; the
     *  tunnel's per-CONNECT site scoping reads it). */
    public static void setForegroundHost(String host) {
        sForegroundHost = host == null ? "" : host;
    }

    /**
     * THE INSTALL: start the loopback server (once) and set the WebView
     * proxy override (once). Idempotent; the ProxyController call posts
     * to WebView's own threads (the direct executor rides them).
     * v1.4.37-beta64 — THE FAST GATE: under the fast preset the override
     * is NOT installed (and any earlier override is cleared): fast pays
     * no request the loopback hop — the interceptor's block verdict
     * answers the poison response directly (the beta23 failed-request
     * law, ERR_CONTENT_DECODING_FAILED — still a failed subresource, the
     * honest blocker signal; the connection-level net::ERR the tunnel
     * gives is the non-Fast tiers' law). The fast tier trades the
     * connection-level probe signal for the stopwatch (the named design
     * trade — the owner's acceptance is the per-nav finish, and a
     * no-cors probe fetch resolving at headers is the WebView's own
     * methodology limit, documented since beta23). Userscripts and the
     * cosmetic injection ride their own doc-start arms (they never
     * touched the tunnel — verified in the beta64 round's trace).
     */
    public static void install(Context c) {
        try {
            if (!available()) return;
            if (!Prefs.get(c).adblockEnabled()) return;
            if (sDeaths.get() > 2) {
                // the restart budget is spent: fail to direct (the
                // interceptor's poison path resumes owning every block)
                try { clear(c); } catch (Throwable ignored) {}
                return;
            }
            // v1.4.37-beta64 — the tier gate: fast clears (never installs);
            // every other tier installs the beta63 law byte-identical.
            if (presetFast(c)) {
                try { clear(c); } catch (Throwable ignored) {}
                return;
            }
            Server s = sServer;
            if (s == null || !s.alive()) {
                s = new Server(c.getApplicationContext());
                if (!s.alive()) return;
                sServer = s;
                try {
                    Diag.log(c, "tunnel on port=" + s.port
                            + " v" + com.bolt.browser.BuildConfig.VERSION_NAME);
                } catch (Throwable ignored) {}
            }
            if (sOverrideSet.compareAndSet(false, true)) {
                ProxyConfig cfg = new ProxyConfig.Builder()
                        .addProxyRule("127.0.0.1:" + s.port)
                        .build();
                ProxyController.getInstance().setProxyOverride(cfg,
                        Runnable::run,
                        () -> { /* the override's apply ack — nothing rides it */ });
            }
        } catch (Throwable ignored) {}
    }

    /** v1.4.37-beta64 — THE PRESET-SYNC ENTRY (the fast-path round's own
     *  door): fast CLEARS the override (no request pays the hop), every
     *  other tier installs (the beta63 law). Idempotent, never throws;
     *  called at the preset switch (FilterListsActivity's picker click)
     *  and at every engine load completion (BrowserActivity's on-warm
     *  listener) so the override always matches the tier that is
     *  actually parsing. */
    public static void syncPreset(Context c) {
        try {
            if (presetFast(c)) {
                if (sOverrideSet.get()) clear(c);
                return;
            }
            install(c);
        } catch (Throwable ignored) {}
    }

    /** v1.4.37-beta64 — true when the running filter preset is fast (the
     *  tunnel's own tier read; never throws; any failure reads NOT-fast —
     *  protection keeps the tunnel). */
    private static boolean presetFast(Context c) {
        try {
            return "fast".equals(com.bolt.browser.adblock.FilterEngine
                    .currentPreset());
        } catch (Throwable t) {
            return false;
        }
    }

    /** THE UNINSTALL: clear the override (the adblock master switch off,
     *  or the fail-safe path). The server may keep looping idly — every
     *  connection pipes; cheaper than churning the socket. */
    public static void clear(Context c) {
        try {
            sDeaths.set(0);   // an explicit clear re-arms the restart budget
            if (sOverrideSet.compareAndSet(true, false)) {
                ProxyController.getInstance().clearProxyOverride(
                        Runnable::run, () -> {});
            }
        } catch (Throwable ignored) {}
    }

    /** the adblock toggle's wiring: on -> install, off -> clear. */
    public static void apply(Context c) {
        try {
            if (Prefs.get(c).adblockEnabled()) install(c);
            else clear(c);
        } catch (Throwable ignored) {}
    }

    // -------------------------------------------------- the verdict door

    /**
     * THE SHARED VERDICT (the interceptor's defer branch and the server's
     * refuse branch ask the SAME question, so the two layers can never
     * disagree): would the tunnel refuse a CONNECT to [host], given the
     * page host [pageHost] for site scoping? True only when the engine's
     * host-root verdict is a PLAIN block — a $redirect= verdict stays
     * with the interceptor (a neutered resource must SUCCEED; the tunnel
     * has no response to serve).
     */
    public static boolean wouldRefuse(Context c, String host, String pageHost) {
        try {
            if (host == null || host.isEmpty() || !active()) return false;
            return refuseFor(c, Prefs.get(c), FilterEngine.get(),
                    host, pageHost);
        } catch (Throwable t) {
            return false;
        }
    }

    /** v1.4.37-beta90 — stealth pages (ShieldCompat): a refused CONNECT is
     *  exactly what their detector looks for. NOT folded into wouldRefuse:
     *  the popup gate calls that and must keep killing ad popups here. */
    public static boolean stealthPage(Context c, String pageHost) {
        try {
            if (pageHost == null || pageHost.isEmpty()) return false;
            return CosmeticDocStart.upfilesFamily(Fx.baseDomain(pageHost))
                    || com.bolt.browser.adblock.ShieldCompat.hasStealthRule(
                            Prefs.get(c).siteFilters(pageHost));
        } catch (Throwable t) {
            return false;
        }
    }

    /**
     * THE DECISION CORE (package-private — the Robolectric gate drives
     * it over the REAL seeded engine): the shield + site scoping + the
     * engine's host-root verdict, WITHOUT the tunnel-up/override checks
     * (those are the plumbing state; the DECISION is what the bars pin).
     * Fail-open everywhere: any doubt pipes.
     */
    static boolean refuseFor(Context c, Prefs p, FilterEngine eng,
            String host, String pageHost) {
        try {
            if (host == null || host.isEmpty()) return false;
            if (!p.adblockEnabled()) return false;
            if (!eng.ready) return false;   // fail open (the ready law)
            String fg = pageHost != null && !pageHost.isEmpty()
                    ? pageHost : sForegroundHost;
            if (fg != null && !fg.isEmpty()) {
                if (p.siteBool(fg, "noAds", false)) return false;
                if (p.siteAdblock(fg) == 0) return false;
            }
            // v1.4.37-beta87 — THE CAPTCHA PASSTHROUGH: a CONNECT has no
            // resource type, so the lists' `$script` captcha exceptions can
            // never apply here; the captcha host is never refused (the
            // engine's own blocked() carries the same law).
            if (FilterEngine.isCaptchaHost(host)) return false;
            if (p.blockAdult() && eng.isAdultHost(host)) return true;
            String rd = eng.verdict("https://" + host + "/?tunnel=1",
                    (fg == null || fg.isEmpty()) ? null : fg,
                    FilterEngine.Type.OTHER,
                    fg == null || fg.isEmpty() ? null : p.siteFilters(fg));
            return rd != null && rd.isEmpty();
        } catch (Throwable t) {
            return false;
        }
    }

    // ------------------------------------------------------ the server

    /** the loopback CONNECT proxy. One accept thread; one worker per
     *  connection; two pipe threads per live tunnel; refuses read the
     *  first request line only. */
    private static final class Server implements Runnable {

        private final Context appCtx;
        private final ServerSocket ss;
        final int port;
        private final Thread acceptThread;
        private final AtomicInteger connSeq = new AtomicInteger();
        private volatile boolean alive = true;

        Server(Context c) {
            appCtx = c;
            ServerSocket s = null;
            try {
                s = new ServerSocket();
                // loopback ONLY — nothing outside the device can ever
                // reach the refuse engine (or ride the tunnel)
                s.bind(new InetSocketAddress("127.0.0.1", 0), 64);
            } catch (Throwable t) {
                try { if (s != null) s.close(); } catch (Throwable ignored) {}
                s = null;
            }
            ss = s;
            port = s == null ? -1 : s.getLocalPort();
            if (ss == null) {
                alive = false;
                acceptThread = null;
                return;
            }
            acceptThread = new Thread(this, "bolt-tunnel");
            acceptThread.setDaemon(true);
            acceptThread.start();
        }

        boolean alive() {
            return alive && ss != null && !ss.isClosed() && port > 0;
        }

        @Override public void run() {
            try {
                while (alive && !ss.isClosed()) {
                    final Socket client = ss.accept();
                    Thread w = new Thread(() -> serve(client),
                            "bolt-tunnel-c" + connSeq.incrementAndGet());
                    w.setDaemon(true);
                    w.start();
                }
            } catch (Throwable t) {
                // the accept loop died: count it, then let install()'s
                // budget decide (a fresh Server resurrects while budget
                // remains; past budget the override clears to direct)
                alive = false;
                try { ss.close(); } catch (Throwable ignored) {}
                int n = sDeaths.incrementAndGet();
                try {
                    Diag.log(appCtx, "tunnel died deaths=" + n);
                } catch (Throwable ignored) {}
                sServer = null;
                try { install(appCtx); } catch (Throwable ignored) {}
            }
        }

        /** one connection: CONNECT -> verdict + relay or refusal;
         *  absolute-form http -> the plain proxy shape (the engine sees
         *  the full URL there — paths included, in the clear).
         *  v1.4.37-beta29 (P6) — THE RELAY LAW (the field report: "the
         *  websites seem to take a bit long to load"): every allowed
         *  byte of every piped request rode an 8 KB buffered stream
         *  with a 16 KB copy loop — 4 syscalls per 64 KB against the
         *  kernel for the whole page (a heavy page pipes megabytes
         *  through this loopback). The buffers ride 64 KB now (head
         *  streams + the copy array) — a quarter the syscall count on
         *  the same bytes; the refuse verdict ALSO moved AHEAD of the
         *  head drain (a refused CONNECT closes at the first request
         *  line — the test pages that fire hundreds of probe CONNECTs
         *  stop paying a header read each). */
        private void serve(Socket client) {
            Socket upstream = null;
            try {
                client.setTcpNoDelay(true);
                InputStream in = new BufferedInputStream(
                        client.getInputStream(), 64 * 1024);
                OutputStream out = new BufferedOutputStream(
                        client.getOutputStream(), 64 * 1024);
                String line = readLine(in);
                if (line == null) { close(client, null); return; }
                line = line.trim();
                if (line.startsWith("CONNECT ")) {
                    // CONNECT host:port HTTP/1.1
                    String hp = line.substring(8).trim();
                    int sp = hp.indexOf(' ');
                    if (sp > 0) hp = hp.substring(0, sp);
                    String host = hostOf(hp);
                    if (host == null || host.isEmpty()) { close(client, null); return; }
                    // v1.4.37-beta29 (P6) — the verdict BEFORE the drain: a
                    // refused CONNECT never needs the rest of the head — the
                    // socket dies here, a piped one drains below as before.
                    if (refuseHttps(host)) {
                        refused(host, client);
                        return;
                    }
                    drainHeaders(in);
                    upstream = new Socket();
                    upstream.setTcpNoDelay(true);
                    upstream.connect(new InetSocketAddress(host,
                            portOf(hp, 443)), 20_000);
                    out.write("HTTP/1.1 200 Connection established\r\n\r\n".getBytes(
                            java.nio.charset.StandardCharsets.ISO_8859_1));
                    out.flush();
                    // relay: client bytes (in the SAME wrapped stream the
                    // head reads may have buffered ahead) -> upstream
                    final Socket up = upstream;
                    Thread t1 = new Thread(() -> copy(up, out),
                            "bolt-tunnel-p" + connSeq.incrementAndGet());
                    t1.setDaemon(true);
                    t1.start();
                    copy(in, upstream.getOutputStream());   // this worker
                    return;
                }
                // absolute-form proxy request: GET http://host/path HTTP/1.1
                if (line.indexOf(' ') > 0) {
                    String rest = line.substring(line.indexOf(' ') + 1).trim();
                    String method = line.substring(0, line.indexOf(' '));
                    if ("GET".equals(method) || "HEAD".equals(method)
                            || "POST".equals(method) || "PUT".equals(method)
                            || "DELETE".equals(method) || "OPTIONS".equals(method)
                            || "PATCH".equals(method)) {
                        if (!rest.startsWith("http://")) { close(client, null); return; }
                        // the URL and the version ride the rest token
                        // separated by ONE space (an unencoded space cannot
                        // ride a URL — the last space is the honest split)
                        int lastSp = rest.lastIndexOf(' ');
                        String urlTok = lastSp > 0 ? rest.substring(0, lastSp) : rest;
                        java.net.URL abs = new java.net.URL(urlTok);
                        String host = abs.getHost();
                        if (host == null || host.isEmpty()) { close(client, null); return; }
                        String path = abs.getPath() == null || abs.getPath().isEmpty()
                                ? "/" : abs.getPath();
                        String probe = "http://" + host + path
                                + (abs.getQuery() != null ? "?" + abs.getQuery() : "");
                        if (refuseHttp(probe)) {
                            refused(host, client);
                            return;
                        }
                        upstream = new Socket();
                        upstream.setTcpNoDelay(true);
                        upstream.connect(new InetSocketAddress(host, 80), 20_000);
                        // v1.4.37-beta40 (P2) — THE ORIGIN-FORM REWRITE (the
                        // BAETE 400 corpse). THE VERIFIED CORPSE IS WORSE
                        // THAN THE BRIEF'S READ: the old `out.write(line)`
                        // wrote the request line to the CLIENT's stream (the
                        // response-direction!), so the origin NEVER saw a
                        // request line at all — the first HEADER played the
                        // request line's role ("Host: baete.com" parsed as a
                        // malformed method) -> 400 Bad Request, and the
                        // client got its own request line echoed into its
                        // response stream. THE LAW NOW: every request head
                        // on this connection is read + rewritten here —
                        // the origin-form line "METHOD /path?query VER",
                        // every header verbatim EXCEPT the proxy hop's own
                        // (Proxy-Connection / Proxy-Authorization — a proxy
                        // credential never belongs at an origin), Host KEPT
                        // (added from the URL's authority if the head never
                        // carried one — an HTTP/1.1 origin may demand it),
                        // bodies relayed by Content-Length or to the chunked
                        // terminator (a GET has none) — because Chromium
                        // REUSES proxy connections: request #2 rides the
                        // same socket and needs the same rewrite. The
                        // response side stays the raw pipe (upstream ->
                        // client). DIAG: tunnel form=origin host= (the
                        // fallback path — a degenerate head — names itself
                        // form=absolute).
                        try {
                            rewriteClientToUpstream(in, upstream, line, host);
                        } catch (Throwable t) {
                            try {
                                Diag.log(appCtx, "tunnel form=absolute host=" + host
                                        + " cls=" + t.getClass().getSimpleName());
                            } catch (Throwable ignored) {}
                            throw t;
                        }
                        final Socket up = upstream;
                        Thread t1 = new Thread(() -> copy(up, out),
                                "bolt-tunnel-p" + connSeq.incrementAndGet());
                        t1.setDaemon(true);
                        t1.start();
                        // this worker IS the request-rewrite loop above (it
                        // blocks until the connection dies; the copy below
                        // only sees an already-dead stream and exits at once)
                        copy(in, upstream.getOutputStream());
                        return;
                    }
                }
                close(client, null);
            } catch (Throwable t) {
                close(client, upstream);
            }
        }

        /** v1.4.37-beta40 (P2) — THE REQUEST-REWRITE LOOP (client ->
         *  upstream, the absolute-form corpse's whole cure): every request
         *  head riding this proxy connection is read + rewritten to the
         *  ORIGIN-FORM ("METHOD /path?query VER"), the proxy hop's own
         *  headers (Proxy-Connection / Proxy-Authorization) stripped, Host
         *  KEPT verbatim (added from the URL's authority when the head
         *  never carried one), bodies relayed by Content-Length or to the
         *  chunked terminator; the loop then BLOCKS on the next request
         *  line (Chromium reuses proxy connections — request #2 rides the
         *  same socket and needs the same rewrite) and exits on death. A
         *  pinned-socket mismatch (a next request for a DIFFERENT host —
         *  Chromium pools per destination, so this is a degenerate case)
         *  ends the loop honestly instead of misrouting. The response
         *  direction stays the raw pipe (the caller's copy(up, out)). */
        private void rewriteClientToUpstream(InputStream in, Socket upstream,
                String firstLine, String pinnedHost) throws IOException {
            java.io.OutputStream uos = upstream.getOutputStream();
            String line = firstLine;
            for (;;) {
                if (line == null) return;
                line = line.trim();
                if (line.isEmpty()) { line = readLine(in); continue; }
                int sp1 = line.indexOf(' ');
                if (sp1 <= 0) return;
                String method = line.substring(0, sp1);
                String rest = line.substring(sp1 + 1).trim();
                if (!rest.startsWith("http://")) {
                    // not an absolute-form proxy request (a client that
                    // self-speaks origin-form, or garbage): relay the line
                    // verbatim and let the caller's raw pipe take over —
                    // exactly the old behavior for this degenerate shape.
                    uos.write((line + "\r\n").getBytes(
                            java.nio.charset.StandardCharsets.ISO_8859_1));
                    uos.flush();
                    return;
                }
                int lastSp = rest.lastIndexOf(' ');
                String urlTok = lastSp > 0 ? rest.substring(0, lastSp) : rest;
                String ver = lastSp > 0 ? rest.substring(lastSp + 1).trim()
                        : "HTTP/1.1";
                java.net.URL abs = new java.net.URL(urlTok);
                String host = abs.getHost();
                if (host == null || host.isEmpty()) return;
                if (!host.equalsIgnoreCase(pinnedHost)) return;
                String path = abs.getPath() == null || abs.getPath().isEmpty()
                        ? "/" : abs.getPath();
                String q = abs.getQuery();
                StringBuilder hb = new StringBuilder(128);
                hb.append(method).append(' ').append(path)
                        .append(q != null ? "?" + q : "")
                        .append(' ').append(ver).append("\r\n");
                boolean sawHost = false;
                long contentLen = -1L;
                boolean chunked = false;
                for (;;) {
                    String h = readLine(in);
                    if (h == null) { uos.flush(); return; }   // client died mid-head
                    if (h.isEmpty()) break;                    // head done
                    int ci = h.indexOf(':');
                    String hk = ci > 0 ? h.substring(0, ci).trim() : "";
                    if ("Proxy-Connection".equalsIgnoreCase(hk)
                            || "Proxy-Authorization".equalsIgnoreCase(hk)) {
                        continue;               // the proxy hop's own — never at an origin
                    }
                    if ("Host".equalsIgnoreCase(hk)) sawHost = true;
                    if ("Content-Length".equalsIgnoreCase(hk)) {
                        try { contentLen = Long.parseLong(h.substring(ci + 1).trim()); }
                        catch (Throwable ignored) {}
                    }
                    if ("Transfer-Encoding".equalsIgnoreCase(hk)
                            && h.toLowerCase(java.util.Locale.ROOT).contains("chunked")) {
                        chunked = true;
                    }
                    hb.append(h).append("\r\n");
                }
                if (!sawHost) {
                    int aport = abs.getPort();
                    hb.append("Host: ").append(host)
                            .append(aport > 0 && aport != 80 ? ":" + aport : "")
                            .append("\r\n");
                }
                hb.append("\r\n");
                uos.write(hb.toString().getBytes(
                        java.nio.charset.StandardCharsets.ISO_8859_1));
                // the body: exactly Content-Length bytes, or the chunked
                // stream to its terminator (a GET has none)
                if (chunked) {
                    relayChunked(in, uos);
                } else if (contentLen > 0) {
                    relayN(in, uos, contentLen);
                }
                uos.flush();
                try {
                    Diag.log(appCtx, "tunnel form=origin host=" + host
                            + " line=" + method + " " + path
                            + (q != null ? "?" : ""));
                } catch (Throwable ignored) {}
                line = readLine(in);   // blocks: the reused request or death
            }
        }

        /** v1.4.37-beta40 (P2) — relay exactly [n] raw bytes. */
        private static void relayN(InputStream in, java.io.OutputStream uos,
                long n) throws IOException {
            byte[] buf = new byte[16 * 1024];
            long done = 0;
            while (done < n) {
                int want = (int) Math.min(buf.length, n - done);
                int r = in.read(buf, 0, want);
                if (r < 0) return;
                uos.write(buf, 0, r);
                done += r;
            }
        }

        /** v1.4.37-beta40 (P2) — relay a chunked body to its terminator
         *  (size lines + raw chunk bytes + the post-chunk CRLF + the
         *  trailer lines to the blank line). */
        private static void relayChunked(InputStream in,
                java.io.OutputStream uos) throws IOException {
            for (;;) {
                String sz = readLine(in);
                if (sz == null) return;
                uos.write((sz + "\r\n").getBytes(
                        java.nio.charset.StandardCharsets.ISO_8859_1));
                long n = -1L;
                try { n = Long.parseLong(sz.split(";")[0].trim(), 16); }
                catch (Throwable ignored) {}
                if (n <= 0) {
                    // the terminator chunk: trailer lines to the blank line
                    for (;;) {
                        String tl = readLine(in);
                        if (tl == null) return;
                        uos.write((tl + "\r\n").getBytes(
                                java.nio.charset.StandardCharsets.ISO_8859_1));
                        if (tl.isEmpty()) return;
                    }
                }
                relayN(in, uos, n);
                String crlf = readLine(in);   // the CRLF after the chunk data
                if (crlf == null) return;
                uos.write("\r\n".getBytes(
                        java.nio.charset.StandardCharsets.ISO_8859_1));
            }
        }

        /** the CONNECT verdict (host-root semantics; Type.OTHER; the
         *  foreground site scoping rides wouldRefuse). */
        private boolean refuseHttps(String host) {
            if (stealthPage(appCtx, sForegroundHost)) return false;
            return wouldRefuse(appCtx, host, sForegroundHost);
        }

        /** the absolute-form verdict: plain http carries the path in the
         *  clear, so even path-shaped rules are honest here. */
        private boolean refuseHttp(String fullUrl) {
            try {
                Prefs p = Prefs.get(appCtx);
                if (!p.adblockEnabled()) return false;
                if (stealthPage(appCtx, sForegroundHost)) return false;
                FilterEngine eng = FilterEngine.get();
                if (!eng.ready) return false;
                String fg = sForegroundHost;
                if (fg != null && !fg.isEmpty()) {
                    if (p.siteBool(fg, "noAds", false)) return false;
                    if (p.siteAdblock(fg) == 0) return false;
                }
                String rd = eng.verdict(fullUrl,
                        (fg == null || fg.isEmpty()) ? null : fg,
                        FilterEngine.Type.OTHER,
                        fg == null || fg.isEmpty() ? null : p.siteFilters(fg));
                return rd != null && rd.isEmpty();
            } catch (Throwable t) {
                return false;
            }
        }

        /** THE REFUSAL: no bytes, no response — the socket closes. The
         *  renderer reads the EOF as a connection failure and the load
         *  fails with a real net::ERR_* (exactly what an unreachable
         *  host gives; the page's fetch() rejects, its <img> fires
         *  onerror — the honest blocker signal, no theater). */
        private void refused(String host, Socket client) {
            try {
                if (sLogged.add(host)) {
                    try {
                        // v1.4.37-beta33 (P1) — THE FULL-HOST EVIDENCE (the
                        // Send Anywhere round's lesson): the old line rode
                        // Fx.diagHost (BASE DOMAIN + path hash) — a
                        // cloudfront refusal named only "cloudfront.net",
                        // and the SUBDOMAIN (the actual refused distribution
                        // — an ad host or a file relay) was LOST FOREVER.
                        // A refused CONNECT's full host IS the evidence (an
                        // ad/relay host carries no secret), so the line now
                        // names it verbatim with the base-domain tag riding
                        // beside — the next "transfer dies after a few KB"
                        // report reads exactly which host was refused.
                        Diag.log(appCtx, "tunnel refuse host=" + host
                                + " base=" + Fx.diagHost(
                                        "https://" + host + "/"));
                    } catch (Throwable ignored) {}
                }
                try { noteRefusal(host); } catch (Throwable ignored) {}
                try {
                    com.bolt.browser.util.VoltStats.noteBlocked(appCtx);
                } catch (Throwable ignored) {}
                com.bolt.browser.util.DevLog.net("https://" + host + "/",
                        "OTHER", "block");
            } catch (Throwable ignored) {}
            close(client, null);
        }

        /** read one CRLF-terminated line from the request head. */
        private static String readLine(InputStream in) throws IOException {
            StringBuilder sb = new StringBuilder(96);
            int c;
            while ((c = in.read()) != -1) {
                if (c == '\n') break;
                if (c != '\r') sb.append((char) c);
                if (sb.length() > 16 * 1024) return null;
            }
            if (c == -1 && sb.length() == 0) return null;
            return sb.toString();
        }

        /** consume the request head up to the blank line (the CONNECT
         *  head carries nothing Bolt needs; anything after it is tunnel
         *  payload that flows through the wrapped streams). */
        private static void drainHeaders(InputStream in) throws IOException {
            int lines = 0;
            while (lines < 128) {
                String h = readLine(in);
                if (h == null || h.isEmpty()) return;
                lines++;
            }
        }

        /** copy until EOF/error; both ends close when either direction
         *  ends (a tunnel is only as alive as its weaker side).
         *  v1.4.37-beta29 (P6) — the copy array rides 64 KB (THE RELAY
         *  LAW — a quarter the syscalls per byte through the loopback). */
        private static void copy(InputStream from, OutputStream to) {
            try {
                byte[] b = new byte[64 * 1024];
                int n;
                while ((n = from.read(b)) != -1) {
                    to.write(b, 0, n);
                    to.flush();
                }
            } catch (Throwable ignored) {
            } finally {
                try { to.close(); } catch (Throwable ignored) {}
                try { from.close(); } catch (Throwable ignored) {}
            }
        }

        private static void copy(Socket from, OutputStream to) {
            try {
                copy(from.getInputStream(), to);
            } catch (Throwable ignored) {}
        }

        private static void close(Socket a, Socket b) {
            try { if (a != null) a.close(); } catch (Throwable ignored) {}
            try { if (b != null) b.close(); } catch (Throwable ignored) {}
        }

    }

    // ------------------------------------------------ the parse door

    /** "host:port" -> host (IPv6 [::1]:443 handled). Package-private:
     *  the gate's compiled probe + the Robolectric suite pin it. */
    static String hostOf(String hp) {
        if (hp == null) return null;
        hp = hp.trim();
        if (hp.startsWith("[")) {
            int e = hp.indexOf(']');
            return e > 0 ? hp.substring(1, e) : hp;
        }
        int c = hp.lastIndexOf(':');
        return c > 0 ? hp.substring(0, c) : hp;
    }

    /** "host:port" -> port (the given default when absent/garbled). */
    static int portOf(String hp, int def) {
        try {
            if (hp.startsWith("[")) {
                int e = hp.indexOf(']');
                if (e < 0) return def;
                hp = hp.substring(e + 1);
            }
            int c = hp.lastIndexOf(':');
            // >= 0 (not > 0): after stripping "[::1]" the remainder is
            // ":8443" — the colon sits at index 0 (the beta24 probe catch)
            return c >= 0 ? Integer.parseInt(hp.substring(c + 1)) : def;
        } catch (Throwable t) {
            return def;
        }
    }
}
