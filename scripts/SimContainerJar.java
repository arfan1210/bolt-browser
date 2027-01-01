import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/** SimContainerJar — v1.4.37-beta92 (Round 4 hotfix) probe: the container
 *  cookie scope + the jar-on-disk probe, transcribed from
 *  BrowserActivity.copyCookiesToJar's per-cookie decision and
 *  containerJarOnDisk's registry/rows law. The probe feeds both the beta92
 *  law and the beta91 law it retired the SAME inputs and asserts the
 *  difference — so a regression back to the old branch fails by name.
 *  (The REAL methods run under Robolectric — ContainerCookieJarTest; this
 *  Sim is the ladder's own compile-and-run instrument.)
 *  Fixtures ride the example family only (the privacy law). */
public class SimContainerJar {
    static int fails = 0;

    static void need(boolean ok, String what) {
        if (!ok) {
            fails++;
            System.out.println("  FAIL: " + what);
        }
    }

    /** Fx.baseDomain, transcribed (the two-label rule the fixtures need). */
    static String baseDomain(String host) {
        host = host.toLowerCase();
        if (host.startsWith("www.")) host = host.substring(4);
        String[] p = host.split("\\.");
        if (p.length <= 2) return host;
        return p[p.length - 2] + "." + p[p.length - 1];
    }

    /** the per-cookie decision, transcribed from copyCookiesToJar. */
    static String beta92(String targetUrl, String one, String base,
                        Set<String> seenDomain, int[] tally) {
        int eq = one.indexOf('=');
        String name = one.substring(0, eq);
        boolean hostPrefix = name.startsWith("__Host-");
        if (hostPrefix) {
            tally[1]++;
            return targetUrl + " :: " + one + "; Path=/; SameSite=None; Secure";
        }
        String fam = name + "@" + base;
        if (!seenDomain.add(fam)) return null;
        tally[0]++;
        return "https://" + base + "/ :: " + one + "; Domain=" + base
                + "; Path=/; SameSite=None; Secure";
    }

    /** the RETIRED beta91 decision: __Host- AND __Secure- host-only. */
    static String beta91(String targetUrl, String one, String base,
                         Set<String> seenDomain, int[] tally) {
        int eq = one.indexOf('=');
        String name = one.substring(0, eq);
        boolean hostPrefix = name.startsWith("__Host-");
        boolean securePrefix = name.startsWith("__Secure-");
        if (hostPrefix || securePrefix) {
            tally[1]++;
            return targetUrl + " :: " + one + "; Path=/; SameSite=None; Secure";
        }
        String fam = name + "@" + base;
        if (!seenDomain.add(fam)) return null;
        tally[0]++;
        return "https://" + base + "/ :: " + one + "; Domain=" + base
                + "; Path=/; SameSite=None; Secure";
    }

    /** the source jar's lines for a target (the getCookie shape:
     *  "name=value; ..." pairs, the attrs NOT exposed). */
    static List<String> run(boolean fixed, String[] hosts, Map<String, List<String>> jar) {
        List<String> out = new ArrayList<>();
        Set<String> seenTargets = new HashSet<>();
        Set<String> seenDomain = new HashSet<>();
        int[] tally = new int[2];
        for (String h : hosts) {
            String base = baseDomain(h);
            for (String hh : new String[]{h, base}) {
                String url = "https://" + hh + "/";
                if (!seenTargets.add(url)) continue;
                for (String one : jar.getOrDefault(url, new ArrayList<String>())) {
                    String line = fixed ? beta92(url, one, base, seenDomain, tally)
                            : beta91(url, one, base, seenDomain, tally);
                    if (line != null) out.add(line);
                }
            }
        }
        out.add("TALLY domain=" + tally[0] + " hostonly=" + tally[1]);
        return out;
    }

    static int indexOfName(List<String> lines, String name) {
        for (int i = 0; i < lines.size(); i++) {
            String l = lines.get(i);
            if (l.substring(l.indexOf(":: ") + 3).startsWith(name + "=")) return i;
        }
        return -1;
    }

    // ---- the jar-on-disk law (transcribed from containerJarOnDisk) ----
    static final Pattern SHAPE = Pattern.compile("Profile [0-9]{1,9}");
    static final Pattern ENTRY = Pattern.compile(
            "\\{[^{}]*\"name\"\\s*:\\s*\"([^\"]+)\"[^{}]*\"path\"\\s*:\\s*\"([^\"]+)\"[^{}]*\\}");

    /** [0] = the state (2 rows / 1 empty / -1 no file / 0 unreadable),
     *  [1] = registered? ; jars: path -> {length, rows} */
    static int[] probeBeta92(String registry, String want, Map<String, int[]> jars) {
        if (registry == null) return new int[]{0, 0};
        Matcher m = ENTRY.matcher(registry);
        while (m.find()) {
            if (!want.equals(m.group(1))) continue;
            String path = m.group(2);
            if (!SHAPE.matcher(path).matches()) return new int[]{0, 0};
            int[] jar = jars.get(path);
            if (jar == null) return new int[]{-1, 1};
            if (jar[1] > 0) return new int[]{2, 1};
            return new int[]{1, 1};
        }
        return new int[]{0, 0};
    }

    /** the RETIRED beta91 law: the name-derived guesses + length > 0. */
    static boolean probeBeta91(String want, Map<String, int[]> jars) {
        for (String cand : new String[]{"Profiles/" + want, want}) {
            int[] jar = jars.get(cand);
            if (jar != null && jar[0] > 0) return true;
        }
        return false;
    }

    public static void main(String[] args) {
        System.out.println("A. THE COPY LOOP (the __Secure- domain scope)");
        Map<String, List<String>> jar = new HashMap<>();
        // a DOMAIN-wide family shows up in the read of every subdomain; a
        // __Host- cookie is host-only and shows up ONLY at its own host
        List<String> domain = new ArrayList<>();
        domain.add("__Secure-1PSID=s1");
        domain.add("__Secure-3PSID=s3");
        domain.add("SID=o");
        List<String> at = new ArrayList<>(domain);
        at.add("__Host-GAPS=g");
        jar.put("https://accounts.example.com/", at);
        jar.put("https://example.com/", domain);
        jar.put("https://www.example.com/", domain);
        String[] hosts = {"accounts.example.com", "www.example.com"};
        List<String> fixed = run(true, hosts, jar);
        List<String> old = run(false, hosts, jar);
        for (String l : fixed) System.out.println("  beta92> " + l);
        for (String l : old) System.out.println("  beta91> " + l);

        String secure = fixed.get(indexOfName(fixed, "__Secure-1PSID"));
        need(secure.contains("; Domain=example.com; Path=/; SameSite=None; Secure"),
                "a __Secure- copy lands Domain=<base> + Secure (the fix)");
        need(secure.startsWith("https://example.com/ :: "),
                "the __Secure- copy is written against the BASE (domain scope)");
        String secure3 = fixed.get(indexOfName(fixed, "__Secure-3PSID"));
        need(secure3.contains("; Domain=example.com;"), "the 3PSID family rides the same leg");
        String host = fixed.get(indexOfName(fixed, "__Host-GAPS"));
        need(host.startsWith("https://accounts.example.com/ :: ")
                        && host.endsWith("__Host-GAPS=g; Path=/; SameSite=None; Secure")
                        && !host.contains("Domain="),
                "a __Host- copy lands HOST-ONLY (no Domain) + Secure + Path=/");
        String ord = fixed.get(indexOfName(fixed, "SID"));
        need(ord.contains("; Domain=example.com;"), "an ordinary name rides the domain leg");
        need(fixed.get(fixed.size() - 1).equals("TALLY domain=3 hostonly=1"),
                "the tally: domain=3 hostonly=1 (the proving line's own counts)");
        need(fixed.size() == 5, "four families, each ONCE (the dedup kills the host+base double read)");
        for (String l : fixed) {
            if (l.startsWith("TALLY")) continue;
            need(l.endsWith("; Path=/; SameSite=None; Secure"),
                    "every copy carries Path=/ + SameSite=None; Secure");
        }
        String oldSecure = old.get(indexOfName(old, "__Secure-1PSID"));
        need(oldSecure.startsWith("https://accounts.example.com/ :: ")
                        && !oldSecure.contains("Domain="),
                "the beta91 branch wrote __Secure- HOST-ONLY (the corpse, shown on the same input)");
        need(old.get(old.size() - 1).equals("TALLY domain=1 hostonly=7"),
                "the beta91 tally on the same input: domain=1 hostonly=7 (every "
                + "__Secure- family re-written host-only at each subdomain)");
        // the scope the fix buys: a page on the SIBLING subdomain
        // what a page on the SIBLING subdomain (www.example.com) receives: a
        // copy scoped Domain=example.com reaches it; a host-only copy at
        // example.com or accounts.example.com does NOT. Both laws write a
        // copy against the base read; only the beta92 one carries the scope.
        boolean sibling92 = false, sibling91 = false;
        for (String l : fixed) {
            if (l.startsWith("https://example.com/ :: __Secure-1PSID=") && l.contains("Domain=")) sibling92 = true;
        }
        for (String l : old) {
            if (l.startsWith("https://example.com/ :: __Secure-1PSID=") && l.contains("Domain=")) sibling91 = true;
        }
        // what a page on the SIBLING subdomain would receive: the beta92 law
        // wrote ONE Domain=example.com copy (reaches every subdomain); the
        // beta91 law wrote only host-only copies (accounts.example.com alone)
        need(sibling92 && !sibling91,
                "the sibling subdomain (www.example.com, base example.com) receives the "
                        + "beta92 Domain=example.com copy and NEVER the beta91 host-only one");

        System.out.println("B. THE JAR-ON-DISK PROBE (registry + rows, never a guess)");
        String want = "bolt-container-1";
        String reg = "{\"profile.counter\": 9, \"profile.list\":["
                + "{\"name\":\"bolt-container-2\",\"path\":\"Profile 3\"},"
                + "{\"name\":\"bolt-container-1\",\"path\":\"Profile 7\"}]}";
        Map<String, int[]> jars = new HashMap<>();
        jars.put("Profile 7", new int[]{36864, 12});
        jars.put("Profile 3", new int[]{36864, 0});
        int[] ok = probeBeta92(reg, want, jars);
        System.out.println("  beta92> registered rows -> state=" + ok[0] + " registered=" + ok[1]);
        need(ok[0] == 2 && ok[1] == 1, "the registered jar with rows answers TRUE "
                + "(the counter 7 is NOT the container number 1 — only the registry resolves it)");
        need(!probeBeta91(want, jars),
                "the beta91 probe answered FALSE on the same REAL layout (it could NEVER fire)");
        Map<String, int[]> emptyJars = new HashMap<>();
        emptyJars.put("Profile 7", new int[]{36864, 0});
        int[] empty = probeBeta92(reg, want, emptyJars);
        System.out.println("  beta92> schema-only -> state=" + empty[0]);
        need(empty[0] == 1, "a schema-only, zero-row jar (36 KB on disk) is EMPTY — the first "
                + "copy-open seeds (the false positive the brief forbids)");
        Map<String, int[]> freshJars = new HashMap<>();
        freshJars.put("Profiles/bolt-container-1", new int[]{36864, 40});
        freshJars.put("bolt-container-1", new int[]{36864, 40});
        int[] unreg = probeBeta92(reg.replace(",{\"name\":\"bolt-container-1\",\"path\":\"Profile 7\"}", ""), want, freshJars);
        System.out.println("  beta92> unregistered -> state=" + unreg[0] + " registered=" + unreg[1]);
        need(unreg[0] == 0 && unreg[1] == 0, "an UNREGISTERED name answers FALSE even with a "
                + "logged-in jar behind the beta91 guessed dirs");
        need(probeBeta91(want, freshJars),
                "the beta91 probe answered TRUE behind a guessed dir (a path no Chromium writes)");
        int[] none = probeBeta92(null, want, jars);
        need(none[0] == 0 && none[1] == 0, "no registry answers FALSE");
        for (String bad : new String[]{"Default", "../x", "/data/x", "Profile 7/../..",
                "Profile ", "Profile x", want}) {
            String r = "{\"profile.list\":[{\"name\":\"" + want + "\",\"path\":\"" + bad + "\"}]}";
            int[] st = probeBeta92(r, want, jars);
            need(st[0] == 0 && st[1] == 0, "refused shape: \"" + bad + "\"");
        }
        int[] missing = probeBeta92(reg, want, new HashMap<String, int[]>());
        need(missing[0] == -1, "registered but the Cookies file is missing -> no-jar (FALSE)");
        int[] other = probeBeta92(reg, "bolt-container-9", jars);
        need(other[0] == 0, "an unknown name answers FALSE");

        System.out.println(fails == 0 ? "ALL GREEN — SimContainerJar"
                : "FAILURES: " + fails);
        System.exit(fails == 0 ? 0 : 1);
    }
}
