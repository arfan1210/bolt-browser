
// the v1.4.37-beta24 compiled probe: TunnelBlock's CONNECT parsing
// transcribed verbatim (hostOf/portOf are package-private in the app;
// the probe mirrors them exactly — the gate pins the BEHAVIOR).
class ProbeTunnel {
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
    static String connTarget(String line) {
        // "CONNECT host:port HTTP/1.1" -> host:port
        if (!line.startsWith("CONNECT ")) return null;
        String hp = line.substring(8).trim();
        int sp = hp.indexOf(' ');
        if (sp > 0) hp = hp.substring(0, sp);
        return hp;
    }
    public static void main(String[] a) {
        int bad = 0;
        String[] conns = {
            "CONNECT adnxs.com:443 HTTP/1.1",
            "CONNECT  doubleclick.net:443  HTTP/1.1",
            "CONNECT [::1]:8443 HTTP/1.1",
            "CONNECT host.with.dots.and-dashes.example:443 HTTP/1.1",
        };
        String[] hosts = {"adnxs.com", "doubleclick.net", "::1",
                "host.with.dots.and-dashes.example"};
        int[] ports = {443, 443, 8443, 443};
        for (int i = 0; i < conns.length; i++) {
            String t = connTarget(conns[i]);
            if (t == null || !hostOf(t).equals(hosts[i])
                    || portOf(t, 443) != ports[i]) {
                System.out.println("  MISMATCH " + conns[i] + " -> "
                        + hostOf(t) + ":" + portOf(t, 443));
                bad++;
            }
        }
        if (connTarget("GET http://x/ HTTP/1.1") != null) { bad++; }
        if (hostOf(null) != null) { bad++; }
        if (portOf("garbage", 443) != 443) { bad++; }
        if (bad > 0) System.exit(1);
        System.out.println("  probe: CONNECT parser OK (4 shapes + guards)");
    }
}
