import java.io.*;
import java.net.*;
import java.nio.charset.StandardCharsets;
import java.util.Locale;

/** SimTunnelForm — v1.4.37-beta40 (P2) probe: the origin-form rewrite's
 *  own byte-level truth, transcribed from TunnelBlock.serve's loop. The
 *  client stream carries the BAETE-class absolute-form request (with the
 *  proxy hop's own headers), a reused follow-up request, and a body'd
 *  POST; the probe asserts the upstream stream the loop produces. */
public class SimTunnelForm {
    static String readLine(InputStream in) throws IOException {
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

    static void relayN(InputStream in, OutputStream uos, long n) throws IOException {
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

    static void relayChunked(InputStream in, OutputStream uos) throws IOException {
        for (;;) {
            String sz = readLine(in);
            if (sz == null) return;
            uos.write((sz + "\r\n").getBytes(StandardCharsets.ISO_8859_1));
            long n = -1L;
            try { n = Long.parseLong(sz.split(";")[0].trim(), 16); }
            catch (Throwable ignored) {}
            if (n <= 0) {
                for (;;) {
                    String tl = readLine(in);
                    if (tl == null) return;
                    uos.write((tl + "\r\n").getBytes(StandardCharsets.ISO_8859_1));
                    if (tl.isEmpty()) return;
                }
            }
            relayN(in, uos, n);
            String crlf = readLine(in);
            if (crlf == null) return;
            uos.write("\r\n".getBytes(StandardCharsets.ISO_8859_1));
        }
    }

    static void rewriteClientToUpstream(InputStream in, ByteArrayOutputStream upstream,
            String firstLine, String pinnedHost) throws IOException {
        String line = firstLine;
        for (;;) {
            if (line == null) return;
            line = line.trim();
            if (line.isEmpty()) { line = readLine(in); continue; }
            int sp1 = line.indexOf(' ');
            if (sp1 <= 0) return;
            String method = line.substring(0, sp1);
            String rest = line.substring(sp1 + 1).trim();
            if (!rest.startsWith("http://")) return;
            int lastSp = rest.lastIndexOf(' ');
            String urlTok = lastSp > 0 ? rest.substring(0, lastSp) : rest;
            String ver = lastSp > 0 ? rest.substring(lastSp + 1).trim() : "HTTP/1.1";
            URL abs = new URL(urlTok);
            String host = abs.getHost();
            if (host == null || host.isEmpty()) return;
            if (!host.equalsIgnoreCase(pinnedHost)) return;
            String path = abs.getPath() == null || abs.getPath().isEmpty() ? "/" : abs.getPath();
            String q = abs.getQuery();
            StringBuilder hb = new StringBuilder(128);
            hb.append(method).append(' ').append(path)
              .append(q != null ? "?" + q : "").append(' ').append(ver).append("\r\n");
            boolean sawHost = false;
            long contentLen = -1L;
            boolean chunked = false;
            for (;;) {
                String h = readLine(in);
                if (h == null) { return; }
                if (h.isEmpty()) break;
                int ci = h.indexOf(':');
                String hk = ci > 0 ? h.substring(0, ci).trim() : "";
                if ("Proxy-Connection".equalsIgnoreCase(hk)
                        || "Proxy-Authorization".equalsIgnoreCase(hk)) continue;
                if ("Host".equalsIgnoreCase(hk)) sawHost = true;
                if ("Content-Length".equalsIgnoreCase(hk)) {
                    try { contentLen = Long.parseLong(h.substring(ci + 1).trim()); }
                    catch (Throwable ignored) {}
                }
                if ("Transfer-Encoding".equalsIgnoreCase(hk)
                        && h.toLowerCase(Locale.ROOT).contains("chunked")) chunked = true;
                hb.append(h).append("\r\n");
            }
            if (!sawHost) {
                int aport = abs.getPort();
                hb.append("Host: ").append(host)
                  .append(aport > 0 && aport != 80 ? ":" + aport : "").append("\r\n");
            }
            hb.append("\r\n");
            upstream.write(hb.toString().getBytes(StandardCharsets.ISO_8859_1));
            if (chunked) relayChunked(in, upstream);
            else if (contentLen > 0) relayN(in, upstream, contentLen);
            line = readLine(in);
        }
    }

    static int fails = 0;
    static void need(boolean cond, String what) {
        System.out.println((cond ? "  ok: " : "  FAIL: ") + what);
        if (!cond) fails++;
    }

    public static void main(String[] a) throws Exception {
        // 1. the BAETE corpse: absolute-form + proxy headers + no Host
        // (the first request line was already CONSUMED from the socket by
        // serve()'s readLine — it rides the ARG, the stream starts at the
        // head; the probe's first build wrongly duplicated it in the
        // stream and the loop honestly read it back as a "header")
        String req1 = "Proxy-Connection: keep-alive\r\n"
                + "Accept: text/html\r\n"
                + "\r\n"
                // 2. the reused follow-up request (same socket)
                + "GET http://baete.com/pixel.gif HTTP/1.1\r\n"
                + "Host: baete.com\r\n"
                + "\r\n"
                // 3. a body'd POST with Content-Length
                + "POST http://baete.com/sub HTTP/1.1\r\n"
                + "Host: baete.com\r\n"
                + "Content-Length: 5\r\n"
                + "\r\n"
                + "hello";
        ByteArrayInputStream cli = new ByteArrayInputStream(
                req1.getBytes(StandardCharsets.ISO_8859_1));
        ByteArrayOutputStream up = new ByteArrayOutputStream();
        rewriteClientToUpstream(cli, up, "GET http://baete.com/ad?id=7 HTTP/1.1", "baete.com");
        String out = new String(up.toByteArray(), StandardCharsets.ISO_8859_1);
        if (a.length > 0) System.out.println("[OUT] " + out.replace("\r", "\\r").replace("\n", "\\n"));
        need(out.startsWith("GET /ad?id=7 HTTP/1.1\r\n"),
                "the origin-form request line (the 400 corpse's cure)");
        need(out.contains("\r\nAccept: text/html\r\n")
                && !out.contains("Proxy-Connection")
                && !out.contains("Proxy-Authorization"),
                "Proxy-Connection stripped; the ordinary headers ride verbatim");
        need(out.contains("Host: baete.com"),
                "Host added from the URL's authority when the head never carried one");
        need(out.contains("GET /pixel.gif HTTP/1.1\r\nHost: baete.com"),
                "the REUSED follow-up request is rewritten too (Chromium reuses the socket)");
        need(out.endsWith("POST /sub HTTP/1.1\r\nHost: baete.com\r\nContent-Length: 5\r\n\r\nhello"),
                "the Content-Length body relays exactly");
        need(!out.contains("http://baete.com"),
                "no absolute-form URL ever reaches the origin");
        // 2. the pinned-socket mismatch: a different host ends the loop
        ByteArrayInputStream cli2 = new ByteArrayInputStream(
                ("GET http://other.com/x HTTP/1.1\r\nHost: other.com\r\n\r\n")
                        .getBytes(StandardCharsets.ISO_8859_1));
        ByteArrayOutputStream up2 = new ByteArrayOutputStream();
        rewriteClientToUpstream(cli2, up2,
                "GET http://other.com/x HTTP/1.1", "baete.com");
        need(up2.size() == 0,
                "a pinned-socket mismatch relays nothing (the client retries fresh)");
        // 3. chunked body
        ByteArrayInputStream cli3 = new ByteArrayInputStream(
                ("POST http://baete.com/c HTTP/1.1\r\nHost: baete.com\r\nTransfer-Encoding: chunked\r\n\r\n"
                        + "4\r\nabcd\r\n0\r\n\r\n")
                        .getBytes(StandardCharsets.ISO_8859_1));
        ByteArrayOutputStream up3 = new ByteArrayOutputStream();
        rewriteClientToUpstream(cli3, up3,
                "POST http://baete.com/c HTTP/1.1", "baete.com");
        String o3 = new String(up3.toByteArray(), StandardCharsets.ISO_8859_1);
        need(o3.endsWith("4\r\nabcd\r\n0\r\n\r\n"),
                "the chunked body relays to its terminator");
        System.out.println(fails == 0 ? "ALL GREEN — SimTunnelForm"
                : "FAILURES: " + fails);
        System.exit(fails == 0 ? 0 : 1);
    }
}
