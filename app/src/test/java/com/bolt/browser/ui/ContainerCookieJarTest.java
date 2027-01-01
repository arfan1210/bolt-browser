package com.bolt.browser.ui;

import android.database.Cursor;
import android.database.sqlite.SQLiteDatabase;
import android.webkit.CookieManager;
import android.webkit.ValueCallback;
import android.webkit.WebView;

import org.junit.After;
import org.junit.Before;
import org.junit.Test;
import org.junit.runner.RunWith;
import org.robolectric.Robolectric;
import org.robolectric.annotation.Config;

import java.io.File;
import java.io.FileOutputStream;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertNotNull;
import static org.junit.Assert.assertTrue;

/**
 * v1.4.37-beta92 — THE CONTAINER COOKIE HOTFIX PROBES (the V4 law: behavior,
 * not source pins — the real methods on the real BrowserActivity, the
 * app's own real temp data dir, a real SQLite file).
 *
 * P1 — THE __Secure- DOMAIN-SCOPE FIX. The beta91 corpse: the copy loop
 * folded __Secure- names into the __Host- leg, so every __Secure- copy was
 * written HOST-ONLY (no Domain). __Host- must be host-only (the spec's
 * triple); __Secure- requires only Secure — Google's __Secure- family are
 * Domain-wide cookies and the cross-subdomain sign-in broke on the
 * host-only copy. The REAL copyCookiesToJar runs here over a REAL
 * Robolectric cookie jar (the source) into a recording jar (the target):
 * the probe asserts the exact lines the loop emits.
 *
 * P2 — THE JAR-ON-DISK PROBE. The beta91 probe guessed two name-derived
 * dirs (bolt-container-N) that no Chromium layout ever has, and read
 * "file length > 0" as "non-empty" — a zero-cookie SQLite jar is still a
 * multi-KB file. Chromium's real layout: a creation-order counter dir
 * ("Profile <n>") recorded in the WebView registry file "pref_store" under
 * the list pref "profile.list" ({"name","path"}). The probe must trust the
 * registry ONLY and count cookie ROWS; every doubt answers false (a false
 * positive would skip a needed first seed — the worse error).
 *
 * Fixtures ride the example family only (the privacy law): the base
 * domain under test is example.com (accounts.example.com's base).
 */
@RunWith(org.robolectric.RobolectricTestRunner.class)
@Config(sdk = 34)
public class ContainerCookieJarTest {

    private BrowserActivity a;

    @Before
    public void setUp() throws Exception {
        a = Robolectric.buildActivity(BrowserActivity.class).setup().get();
        assertNotNull(a);
    }

    @After
    public void tearDown() throws Exception {
        try { a.finish(); } catch (Throwable ignored) {}
    }

    /** the recording target jar: answers nothing, records every setCookie
     *  line the REAL loop emits (url :: line). Every CookieManager method
     *  is abstract in the SDK stub, so each one is spelled out. */
    @SuppressWarnings("deprecation")
    private static class Rec extends CookieManager {
        final List<String> lines = new ArrayList<>();
        @Override public void setAcceptCookie(boolean accept) {}
        @Override public boolean acceptCookie() { return true; }
        @Override public void setAcceptThirdPartyCookies(WebView w, boolean accept) {}
        @Override public boolean acceptThirdPartyCookies(WebView w) { return false; }
        @Override public void setCookie(String url, String value) {
            lines.add(url + " :: " + value);
        }
        @Override public void setCookie(String url, String value, ValueCallback<Boolean> cb) {
            setCookie(url, value);
            if (cb != null) cb.onReceiveValue(true);
        }
        final java.util.Map<String, String> jar = new java.util.HashMap<>();
        @Override public String getCookie(String url) { return jar.get(url); }
        @Override public void removeSessionCookie() {}
        @Override public void removeSessionCookies(ValueCallback<Boolean> cb) {
            if (cb != null) cb.onReceiveValue(true);
        }
        @Override public void removeAllCookie() {}
        @Override public void removeAllCookies(ValueCallback<Boolean> cb) {
            if (cb != null) cb.onReceiveValue(true);
        }
        @Override public boolean hasCookies() { return !lines.isEmpty(); }
        @Override public void removeExpiredCookie() {}
        @Override public void flush() {}
    }

    private static String name(String line) {
        String l = line.substring(line.indexOf(":: ") + 3);
        int eq = l.indexOf('=');
        return eq > 0 ? l.substring(0, eq) : l;
    }

    private static String attr(String line) {
        return line.substring(line.indexOf(":: ") + 3);
    }

    /** the cookie spec's own domain-match (RFC 6265 §5.1.3), applied to a
     *  line the REAL loop emitted. Robolectric's cookie shadow has NO
     *  notion of a Domain attribute (RoboCookieManager keys a cookie by
     *  the setting URL's host and matches by endsWith), so the scope of an
     *  emitted copy is evaluated HERE, from its own attributes. */
    private static boolean reaches(String line, String host) {
        String at = attr(line);
        String scope = null;
        for (String part : at.split(";")) {
            String t = part.trim();
            if (t.toLowerCase(java.util.Locale.ROOT).startsWith("domain=")) {
                scope = t.substring(7).trim();
            }
        }
        if (scope != null && scope.startsWith(".")) scope = scope.substring(1);
        if (scope != null) {
            return host.equals(scope) || host.endsWith("." + scope);
        }
        // host-only: the URL the copy was written against
        String url = line.substring(0, line.indexOf(" :: "));
        String h = url.substring("https://".length(), url.length() - 1);
        return host.equals(h);
    }

    private static List<String> named(List<String> lines, String name) {
        List<String> out = new ArrayList<>();
        for (String l : lines) {
            if (name(l).equals(name)) out.add(l);
        }
        return out;
    }

    private void seedMainJar(CookieManager src) {
        src.setAcceptCookie(true);
        src.setCookie("https://accounts.example.com/",
                "__Secure-1PSID=s1; Domain=example.com; Path=/; Secure");
        src.setCookie("https://accounts.example.com/",
                "__Secure-3PSID=s3; Domain=example.com; Path=/; Secure; HttpOnly");
        src.setCookie("https://accounts.example.com/",
                "__Host-GAPS=g; Path=/; Secure; HttpOnly");
        src.setCookie("https://accounts.example.com/",
                "SID=o; Domain=example.com; Path=/; Secure; HttpOnly");
    }

    @Test
    public void secureCopiesLandDomainScoped_hostCopiesStayHostOnly() throws Exception {
        seedMainJar(CookieManager.getInstance());
        Rec dst = new Rec();
        HashSet<String> hosts = new HashSet<>();
        hosts.add("accounts.example.com");
        hosts.add("www.example.com");
        hosts.add("example.net");
        int copied = a.copyCookiesToJar(dst, hosts);
        assertEquals("the return value counts the emitted lines", dst.lines.size(), copied);
        // Robolectric's shadow returns a SUBDOMAIN's cookie for the parent
        // URL too (its endsWith host match — real Chromium never returns a
        // host-only cookie for a parent-domain URL), so the loop may see
        // the __Host- family twice; the assertions below are per NAME.
        for (String n : new String[]{"__Secure-1PSID", "__Secure-3PSID", "SID"}) {
            List<String> ls = named(dst.lines, n);
            assertEquals("the " + n + " family is written ONCE (the dedup)", 1, ls.size());
            assertTrue("a __Secure-/ordinary copy is Domain-scoped + Secure: "
                    + ls.get(0),
                    ls.get(0).contains("; Domain=example.com; Path=/; SameSite=None; Secure"));
            assertTrue("written against the base: " + ls.get(0),
                    ls.get(0).startsWith("https://example.com/ :: "));
        }
        for (String l : named(dst.lines, "__Host-GAPS")) {
            assertFalse("a __Host- copy NEVER carries a Domain (the spec's "
                    + "triple): " + l, attr(l).contains("Domain="));
            assertTrue(attr(l).endsWith("__Host-GAPS=g; Path=/; SameSite=None; Secure"));
        }
        int hostLines = named(dst.lines, "__Host-GAPS").size();
        assertTrue("the __Host- family IS copied (host-only)", hostLines >= 1);
        int domainLines = dst.lines.size() - hostLines;
        // THE FIX ITSELF: the __Secure- families are NOT host-only
        for (String l : dst.lines) {
            if (name(l).startsWith("__Secure-")) {
                assertTrue("a __Secure- copy is Domain-scoped (the beta91 "
                        + "corpse wrote it host-only): " + l, l.contains("Domain="));
            }
        }
        // the per-thread tally the proving line reads matches the emission
        int[] tally = a.containerCopyAttrs.get();
        assertEquals("domain copies tallied", domainLines, tally[0]);
        assertEquals("host-only copies tallied", hostLines, tally[1]);
    }

    @Test
    public void domainScopedCopiesReachSiblingHosts_hostOnlyDoNot() throws Exception {
        seedMainJar(CookieManager.getInstance());
        Rec dst = new Rec();
        HashSet<String> hosts = new HashSet<>();
        hosts.add("accounts.example.com");
        a.copyCookiesToJar(dst, hosts);
        // what a page on the SIBLING subdomain would then receive, from the
        // lines the REAL loop emitted (the spec's domain-match):
        boolean siblingSeesSecure = false;
        boolean originSeesHost = false;
        for (String l : dst.lines) {
            String n = name(l);
            if (n.startsWith("__Secure-") && reaches(l, "www.example.com")) {
                siblingSeesSecure = true;
            }
            if (n.startsWith("__Host-")) {
                assertTrue("a host-only copy NEVER reaches the sibling "
                        + "subdomain (www.example.com): " + l,
                        !reaches(l, "www.example.com"));
                assertFalse(l.contains("Domain="));
                if (reaches(l, "accounts.example.com")) originSeesHost = true;
            }
        }
        assertTrue("the Domain-scoped __Secure- copy reaches the SIBLING "
                + "subdomain (the cross-subdomain sign-in leg)", siblingSeesSecure);
        assertTrue("the __Host- copy is present on its own host", originSeesHost);
    }

    @Test
    public void emptyHostsOrNullJarCopyNothing() throws Exception {
        assertEquals(0, a.copyCookiesToJar(null, new HashSet<String>()));
        assertEquals(0, a.copyCookiesToJar(new Rec(), new HashSet<String>()));
        assertEquals(0, a.copyCookiesToJar(new Rec(), null));
    }

    @Test
    public void copyLoopTalliesItsLegsPerThread() throws Exception {
        // the proving line's own counts ("container copy attrs domain=<N>
        // hostonly=<M>") come from THIS thread's tally; a fresh run resets it
        seedMainJar(CookieManager.getInstance());
        HashSet<String> hosts = new HashSet<>();
        hosts.add("accounts.example.com");
        Rec first = new Rec();
        a.copyCookiesToJar(first, hosts);
        int hostLines = named(first.lines, "__Host-GAPS").size();
        int[] tally = a.containerCopyAttrs.get();
        assertEquals("domain copies tallied", first.lines.size() - hostLines, tally[0]);
        assertEquals("host-only copies tallied", hostLines, tally[1]);
        Rec second = new Rec();
        a.copyCookiesToJar(second, hosts);
        tally = a.containerCopyAttrs.get();
        assertEquals("a second run on the same thread RE-counts (no accumulation)",
                second.lines.size() - named(second.lines, "__Host-GAPS").size(), tally[0]);
        assertEquals(named(second.lines, "__Host-GAPS").size(), tally[1]);
        // a different thread carries its OWN tally (the two clone legs never
        // cross-contaminate): the other thread copies a host set that holds
        // NO cookies — its tally reads zero while THIS thread's stays put
        final HashSet<String> bare = new HashSet<>();
        bare.add("example.net");
        final int[] other = new int[]{-1, -1};
        Thread t = new Thread(() -> {
            try {
                a.copyCookiesToJar(new Rec(), bare);
                int[] o = a.containerCopyAttrs.get();
                other[0] = o[0];
                other[1] = o[1];
            } catch (Throwable ignored) {}
        });
        t.start();
        try { t.join(5000); } catch (InterruptedException e) { /* falls through */ }
        assertEquals("the other thread's run counts ITS OWN (zero) copies", 0, other[0]);
        assertEquals(0, other[1]);
        assertEquals("this thread's domain tally is untouched by the other thread",
                second.lines.size() - named(second.lines, "__Host-GAPS").size(),
                a.containerCopyAttrs.get()[0]);
        assertEquals("this thread's host-only tally is untouched by the other thread",
                named(second.lines, "__Host-GAPS").size(), a.containerCopyAttrs.get()[1]);
    }

    // ------------------------------------------------------------ P2 ---

    private File dataDir() {
        return a.getFilesDir().getParentFile();
    }

    private static void write(File f, String body) throws Exception {
        f.getParentFile().mkdirs();
        FileOutputStream o = new FileOutputStream(f);
        try { o.write(body.getBytes(StandardCharsets.UTF_8)); } finally { o.close(); }
    }

    /** the registry exactly as Chromium's pref_store shapes it. */
    private void registry(String root, String json) throws Exception {
        write(new File(new File(dataDir(), root), "pref_store"), json);
    }

    /** a Chromium-shaped Cookies store: the real schema, [rows] example
     *  hosts. ZERO rows still produces a multi-KB SQLite file. */
    private File cookiesDb(String root, String rel, int rows) throws Exception {
        File dir = new File(new File(dataDir(), root), rel);
        dir.mkdirs();
        File f = new File(dir, "Cookies");
        SQLiteDatabase db = SQLiteDatabase.openOrCreateDatabase(f, null);
        db.execSQL("CREATE TABLE IF NOT EXISTS cookies (creation_utc INTEGER NOT NULL,"
                + " host_key TEXT NOT NULL, name TEXT NOT NULL, value TEXT NOT NULL,"
                + " path TEXT NOT NULL, expires_utc INTEGER NOT NULL, is_secure INTEGER NOT NULL,"
                + " is_httponly INTEGER NOT NULL, last_access_utc INTEGER NOT NULL,"
                + " has_expires INTEGER NOT NULL DEFAULT 1, is_persistent INTEGER NOT NULL DEFAULT 1,"
                + " priority INTEGER NOT NULL DEFAULT 1, encrypted_value BLOB DEFAULT '',"
                + " firstpartyonly INTEGER NOT NULL DEFAULT 0)");
        for (int i = 0; i < rows; i++) {
            db.execSQL("INSERT INTO cookies (creation_utc, host_key, name, value, path,"
                    + " expires_utc, is_secure, is_httponly, last_access_utc) VALUES (1,"
                    + " 'example.com', 'k" + i + "', 'v', '/', 0, 1, 1, 1)");
        }
        db.close();
        return f;
    }

    private String reg1(String path) {
        return "{\"profile.counter\": 9, \"profile.list\":["
                + "{\"name\":\"bolt-container-2\",\"path\":\"Profile 3\"},"
                + "{\"name\":\"" + "bolt-container-1\",\"path\":\"" + path + "\"}]}";
    }

    @Test
    public void registeredJarWithRows_answersTrue_viaTheRegistryNotTheId() throws Exception {
        // the counter (Profile 7) is NOT the container number (1): only the
        // registry can resolve it — a name-derived guess never would
        registry("app_webview", reg1("Profile 7"));
        cookiesDb("app_webview", "Profile 7", 12);
        assertTrue(a.containerJarOnDisk(1));
    }

    @Test
    public void schemaOnlyJar_answersFalse_evenThoughTheFileIsMultiKB() throws Exception {
        registry("app_webview", reg1("Profile 2"));
        File f = cookiesDb("app_webview", "Profile 2", 0);
        assertTrue("the ZERO-row jar is still a multi-KB file on disk "
                + "(why file length proves nothing)", f.length() > 1000);
        assertFalse("a zero-cookie jar is NOT a carried session: the first "
                + "copy-open of this id must seed (the false positive the "
                + "brief forbids)", a.containerJarOnDisk(1));
    }

    @Test
    public void unregisteredName_answersFalse_evenIfAGuessedDirHoldsRows() throws Exception {
        registry("app_webview", "{\"profile.counter\": 1, \"profile.list\":["
                + "{\"name\":\"bolt-container-2\",\"path\":\"Profile 1\"}]}");
        // the beta91 candidates, with a logged-in jar behind them
        cookiesDb("app_webview", "bolt-container-1", 40);
        cookiesDb("app_webview", "Profiles/bolt-container-1", 40);
        assertFalse("a first-ever copy-open of a NEW id seeds: only the "
                + "registry may resolve a dir, a guessed path never counts",
                a.containerJarOnDisk(1));
    }

    @Test
    public void noRegistry_answersFalse() throws Exception {
        cookiesDb("app_webview", "Profile 1", 40);
        assertFalse(a.containerJarOnDisk(1));
    }

    @Test
    public void nonProfileShapes_areRefused_evenWithRowsBehindThem() throws Exception {
        // a "Default" mapping is the MAIN jar: trusting it would skip the
        // seed and hand the container nothing
        registry("app_webview", reg1("Default"));
        cookiesDb("app_webview", "Default", 40);
        assertFalse("a Default path is refused (the main jar is never a "
                + "container's)", a.containerJarOnDisk(1));
    }

    @Test
    public void traversingAndAbsolutePaths_areRefused() throws Exception {
        for (String bad : new String[]{"../../x", "/data/x", "Profile 7/../..",
                "Profile ", "Profile x", "bolt-container-1"}) {
            registry("app_webview", reg1(bad));
            assertFalse("refused: " + bad, a.containerJarOnDisk(1));
        }
    }

    @Test
    public void registeredJarFileMissing_answersFalse() throws Exception {
        registry("app_webview", reg1("Profile 4"));
        new File(new File(dataDir(), "app_webview"), "Profile 4").mkdirs();
        assertFalse(a.containerJarOnDisk(1));
    }

    @Test
    public void nonDatabaseCookiesFile_answersFalse() throws Exception {
        registry("app_webview", reg1("Profile 5"));
        write(new File(new File(new File(dataDir(), "app_webview"), "Profile 5"),
                "Cookies"), "not a database at all");
        assertFalse("an unreadable file is never a carried session",
                a.containerJarOnDisk(1));
    }

    @Test
    public void unparsableRegistry_answersFalse() throws Exception {
        registry("app_webview", "{this is not json");
        cookiesDb("app_webview", "Profile 1", 40);
        assertFalse(a.containerJarOnDisk(1));
    }

    @Test
    public void suffixedWebViewRoot_resolvesThroughItsOwnRegistry() throws Exception {
        // the multi-data-dir law: "app_webview_<suffix>" carries its own
        // registry + its own Profile dirs
        registry("app_webview_other", "{\"profile.list\":["
                + "{\"name\":\"bolt-container-1\",\"path\":\"Profile 1\"}]}");
        registry("app_webview_boltinc", "{\"profile.list\":["
                + "{\"name\":\"bolt-container-1\",\"path\":\"Profile 6\"}]}");
        cookiesDb("app_webview_boltinc", "Profile 6", 3);
        assertTrue(a.containerJarOnDisk(1));
    }

    @Test
    public void theRegistryResolver_matchesOnlyItsName_andTheUpstreamShape() throws Exception {
        File reg = File.createTempFile("pref_store", ".json");
        try {
            write(reg, "{\"profile.list\":[{\"name\":\"Default\",\"path\":\"Default\"},"
                    + "{\"name\":\"bolt-container-11\",\"path\":\"Profile 2\"}]}");
            assertEquals("the exact name resolves", "Profile 2",
                    BrowserActivity.containerProfileDirFromRegistry(
                            reg, "bolt-container-11"));
            // a prefix/substring of another name never resolves
            assertNullish(reg, "bolt-container-1");
            assertNullish(reg, "Default");
            write(reg, "{\"profile.list\":[{\"name\":\"bolt-container-1\",\"path\":\"Profile 999\"}]}");
            assertEquals("Profile 999", BrowserActivity.containerProfileDirFromRegistry(
                    reg, "bolt-container-1"));
            write(reg, "{}");
            assertNullish(reg, "bolt-container-1");
        } finally {
            Files.deleteIfExists(reg.toPath());
        }
    }

    private static void assertNullish(File reg, String name) {
        String r = BrowserActivity.containerProfileDirFromRegistry(reg, name);
        assertTrue("expected null for " + name, r == null);
    }

    /** v1.4.37-beta94 (P2a) — THE LOSSY FALLBACK IS COMPLETE: the beta93
     *  Google skip is retired; when the faithful DB clone did not carry,
     *  this loop carries EVERY visited site's cookies — Google too. */
    @Test
    public void lossyFallbackCarriesGoogle_andEveryOtherSite() throws Exception {
        CookieManager src = CookieManager.getInstance();
        src.setAcceptCookie(true);
        src.setCookie("https://accounts.google.com/", "__Secure-1PSID=g; Secure; HttpOnly");
        src.setCookie("https://accounts.google.com/", "SID=g; Secure; HttpOnly");
        src.setCookie("https://www.youtube.com/", "LOGIN_INFO=y; Secure; HttpOnly");
        src.setCookie("https://accounts.example.com/",
                "SID=e; Domain=example.com; Path=/; Secure; HttpOnly");
        Rec dst = new Rec();
        HashSet<String> hosts = new HashSet<>(java.util.Arrays.asList(
                "accounts.google.com", "www.youtube.com", "accounts.example.com"));
        int copied = a.copyCookiesToJar(dst, hosts);
        List<String> names = new ArrayList<>();
        for (String l : dst.lines) names.add(name(l));
        assertTrue("Google's auth names ride the fallback: " + dst.lines,
                names.contains("__Secure-1PSID") && names.contains("SID"));
        assertTrue("youtube rides the fallback", names.contains("LOGIN_INFO"));
        assertEquals("the other site keeps its carryover",
                1, named(dst.lines, "SID").stream()
                        .filter(l -> attr(l).startsWith("SID=e")).count());
        assertEquals("the return value counts the emitted lines", dst.lines.size(), copied);
        int[] tally = a.containerCopyAttrs.get();
        assertEquals("every line rode a counted leg", copied, tally[0] + tally[1]);
    }

    /** v1.4.37-beta94 (P3) — THE READBACK DIAG: three fixed hosts, NAME
     *  counts only; the one line names the seed's lane. */
    @Test
    public void theReadbackDi_countsNames_onlyAndRidesOneLine() throws Exception {
        Rec cm = new Rec();
        cm.jar.put("https://www.google.com/", "__Secure-1PSID=g; SID=s; HSID=h");
        cm.jar.put("https://accounts.google.com/", "__Secure-1PSID=g; SID=s");
        cm.jar.put("https://www.chess.com/", "session=c; cf_clearance=x; _cfuvid=u; ");
        String line = com.bolt.browser.ui.BrowserActivity.readbackCounts(cm, "db-clone");
        assertEquals("the one line that rides the DevLog (counts only)", 
                "container jar readback google=3 accounts=2 chess=3 via=db-clone", line);
        assertEquals("an empty jar reads all zeros",
                "container jar readback google=0 accounts=0 chess=0 via=lossy",
                com.bolt.browser.ui.BrowserActivity.readbackCounts(new Rec(), "lossy"));
        assertEquals("a name-less token is not a cookie", 1,
                com.bolt.browser.ui.BrowserActivity.countNames("a=1;; =2; ;b"));
        assertEquals(0, com.bolt.browser.ui.BrowserActivity.countNames(null));
        assertEquals(0, com.bolt.browser.ui.BrowserActivity.countNames(""));
    }

    /** v1.4.37-beta98 (P1) — THE CLOBBER GUARD: the construction-time
     *  retry must NEVER run over a carried jar or a DONE seed (the beta97
     *  corpse: the seedOk line accepted only "ok", so a CARRIED merge
     *  resolved the seed FAILED and the lossy retry wrote 444
     *  guessed-attribute cookies over the merge's 1781 faithful ones —
     *  the readback read via=retry). The retry's own legitimate class —
     *  a seed that FAILED at the OPEN-TIME PROBE (the manager
     *  materializes only after a WebView attaches) — still runs (the
     *  control leg proves the no-op is the flag's doing, never a dead
     *  method). */
    @Test
    public void theRetry_neverRuns_overACarriedOrSeededJar() {
        synchronized (a.containerCarried) { a.containerCarried.add(7); }
        a.seedSet(7, BrowserActivity.SEED_FAILED);   // carried wins even over a FAILED seed
        synchronized (a.containerCookieInject) { a.containerCookieInject.remove(7); }
        a.retryContainerManagerClone(7);
        synchronized (a.containerCookieInject) {
            assertFalse("a carried jar is sealed — the retry no-ops "
                    + "(no fallback arms)", a.containerCookieInject.contains(7));
        }
        synchronized (a.containerCarried) { a.containerCarried.remove(7); }
        a.seedSet(7, BrowserActivity.SEED_DONE);
        a.retryContainerManagerClone(7);
        synchronized (a.containerCookieInject) {
            assertFalse("a DONE seed never gets the retry either",
                    a.containerCookieInject.contains(7));
        }
        // the CONTROL: a legitimately-FAILED container (the open-time
        // probe failed — the retry's own class) still arms the honest
        // document.cookie fallback under Robolectric (no profile was ever
        // created, so the manager resolves null)
        a.seedSet(8, BrowserActivity.SEED_FAILED);
        synchronized (a.containerCookieInject) { a.containerCookieInject.remove(8); }
        a.retryContainerManagerClone(8);
        synchronized (a.containerCookieInject) {
            assertTrue("the retry still runs for its own class (the probe failed)",
                    a.containerCookieInject.contains(8));
        }
        synchronized (a.containerCookieInject) { a.containerCookieInject.remove(8); }
    }
}
