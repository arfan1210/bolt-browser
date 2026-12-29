import java.util.HashMap;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.ArrayList;
import java.text.SimpleDateFormat;
import java.util.Date;
import java.util.Locale;
import java.util.TimeZone;

/** SimMerge — v1.4.37-beta96 (Round 4 hotfix 5) probe: THE MERGE-COPY's
 *  two laws, transcribed from core/CookieDb — (B) the VALUES come from
 *  MAIN's own CookieManager.getCookie (a stub map here — Chromium's own
 *  decrypt, HttpOnly included; NEVER AES: beta95's decrypt failed for every
 *  row on the owner's device), one read per distinct live (host, path), keyed
 *  host|name; (C) each row's Set-Cookie line is built from the DB's
 *  PLAINTEXT attribute columns (Path / Domain / Secure / HttpOnly /
 *  SameSite / Expires) with that value. A row the stub does not answer is a
 *  MISS and is never written. (The REAL code runs under Robolectric —
 *  CookieDbTest; this Sim is the ladder's own compile-and-run instrument.)
 *  Fixtures ride the example family + the fixed readback hosts (privacy). */
public class SimMerge {
    static int fails = 0;
    static void need(boolean ok, String what) {
        if (!ok) { fails++; System.out.println("  FAIL: " + what); }
        else System.out.println("  ok:   " + what);
    }

    /** one attribute row (the DB's plaintext columns) */
    static final class Row {
        String host, name, path, top;
        int secure, httponly, samesite, hasExpires;
        long expiresUtc;
    }

    /** CookieDb.readValues, transcribed (src = a stub getCookie map) */
    static int unread = 0, dup = 0;
    static HashMap<String, String> readValues(HashMap<String, String> src, List<Row> rows) {
        HashMap<String, String> out = new HashMap<>();
        LinkedHashSet<String> targets = new LinkedHashSet<>();
        for (Row r : rows) targets.add(bare(r.host) + "|" + (r.path == null || r.path.isEmpty() ? "/" : r.path));
        for (String t : targets) {
            int bar = t.indexOf('|');
            String url = "https://" + t.substring(0, bar)
                    + (t.charAt(bar + 1) == '/' ? t.substring(bar + 1) : "/" + t.substring(bar + 1));
            String line = src.get(url);
            if (line == null || line.trim().isEmpty()) { unread++; continue; }
            for (String one : line.split(";")) {
                int eq = one.indexOf('=');
                if (eq <= 0) continue;
                String name = one.substring(0, eq).trim();
                if (name.isEmpty()) continue;
                String key = t.substring(0, bar) + "|" + name;
                if (out.putIfAbsent(key, one.substring(eq + 1)) != null) dup++;
            }
        }
        return out;
    }

    static String bare(String host) { return host.startsWith(".") ? host.substring(1) : host; }

    /** CookieDb.setCookieLine, transcribed */
    static String line(String host, String name, String value, String path, int secure,
                       int httponly, int samesite, int hasExpires, long expiresUtc) {
        StringBuilder sb = new StringBuilder(name).append('=').append(value);
        sb.append("; Path=").append(path == null || path.isEmpty() ? "/" : path);
        if (host.startsWith(".")) sb.append("; Domain=").append(host);
        boolean sec = secure != 0;
        if (sec) sb.append("; Secure");
        if (httponly != 0) sb.append("; HttpOnly");
        if (samesite == 1) sb.append("; SameSite=Lax");
        else if (samesite == 2) sb.append("; SameSite=Strict");
        else if (samesite == 0 && sec) sb.append("; SameSite=None");
        if (hasExpires != 0 && expiresUtc > 0) {
            SimpleDateFormat f = new SimpleDateFormat("EEE, dd MMM yyyy HH:mm:ss 'GMT'", Locale.US);
            f.setTimeZone(TimeZone.getTimeZone("GMT"));
            sb.append("; Expires=").append(f.format(new Date(expiresUtc / 1000 - 11644473600000L)));
        }
        return sb.toString();
    }

    public static void main(String[] args) {
        System.out.println("A. THE VALUES come from a stubbed getCookie (main's own manager) — never AES");
        HashMap<String, String> main = new HashMap<>();
        main.put("https://google.com/", "__Secure-1PSID=g1; SID=g2");
        main.put("https://www.chess.com/", "session=c1");
        List<Row> rows = new ArrayList<>();
        Row r1 = new Row(); r1.host = ".google.com"; r1.name = "__Secure-1PSID"; r1.path = "/";
        r1.secure = 1; r1.httponly = 1; r1.samesite = 0; r1.top = ""; r1.hasExpires = 1;
        r1.expiresUtc = (System.currentTimeMillis() + 30L * 86400000L + 11644473600000L) * 1000L;
        Row r2 = new Row(); r2.host = "www.chess.com"; r2.name = "session"; r2.path = "/"; r2.top = "";
        Row r3 = new Row(); r3.host = ".missing.example"; r3.name = "gone"; r3.path = "/"; r3.top = "";
        rows.add(r1); rows.add(r2); rows.add(r3);
        HashMap<String, String> values = readValues(main, rows);
        need("g1".equals(values.get("google.com|__Secure-1PSID")), "the domain cookie's value came from main's getCookie (host|name key)");
        need("c1".equals(values.get("www.chess.com|session")), "the host-only cookie's value came from main's getCookie");
        need(!values.containsKey("missing.example|gone") && unread == 1,
                "a row main does not answer is a MISS (the read counted unread=1)");

        System.out.println("B. THE LINE from the attribute columns (the brief's probe row)");
        String l1 = line(r1.host, r1.name, values.get("google.com|__Secure-1PSID"), "/", 1, 1, 0, 1, r1.expiresUtc);
        boolean attrs = l1.contains("; HttpOnly") && l1.contains("; Domain=.google.com")
                && l1.contains("; SameSite=None") && l1.contains("; Secure");
        need(attrs, "is_httponly=1 + host_key=.google.com + samesite=0 -> HttpOnly + Domain=.google.com + SameSite=None + Secure: " + l1);
        need(l1.startsWith("__Secure-1PSID=g1;"), "the VALUE in the line is main's answer (g1), not an AES output");
        String l2 = line(r2.host, r2.name, "c1", "/", 0, 0, -1, 0, 0);
        need(l2.equals("session=c1; Path=/"), "a plain host-only session cookie: no Domain, no Expires, no SameSite");
        need(line("www.chess.com", "s", "v", "/", 0, 0, 0, 0, 0).equals("s=v; Path=/"),
                "SameSite=None never rides without Secure");
        System.out.println(fails == 0 ? "ALL GREEN — SimMerge" : "FAILURES: " + fails);
        System.exit(fails == 0 ? 0 : 1);
    }
}
