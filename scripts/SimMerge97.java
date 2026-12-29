import java.util.ArrayList;
import java.util.HashSet;
import java.util.LinkedHashSet;
import java.util.List;

/** SimMerge97 — v1.4.37-beta97 (Round 4 hotfix 6) probe: THE SYNC
 *  MERGE-WRITE's laws, transcribed from core/CookieDb + Chromium's
 *  AwCookieManager. THE DIAGNOSIS THIS ROUND PROVES (the owner's beta96
 *  log: rows=2326 set=0 miss=0 unread=0 fail=1785 dbver=24 why=ok — every
 *  READ answered, every WRITE refused):
 *  (1) THE CORPSE: the beta96 merge wrote via the CALLBACK form
 *      dst.setCookie(url, line, callback). Chromium wraps the callback in
 *      a CookieCallback whose constructor remembers the CALLING thread's
 *      handler and guards it: if (Looper.myLooper() == null) throw new
 *      IllegalStateException("new CookieCallback should be called on a
 *      thread with a running Looper."), which setCookie rethrows as
 *      "SetCookie must be called on a thread with a running Looper."
 *      (android_webview/AwCookieManager.java). The merge runs on the bare
 *      clone thread — no Looper — so EVERY write threw, was caught by the
 *      merge's own catch, counted fail: set=0 fail=1785. THE SIM here
 *      transcribes that law (a ThreadLocal stand-in for the Looper state
 *      of a bare Thread; the REAL law runs under Robolectric + the
 *      owner's device — this Sim is the ladder's compile-and-run
 *      instrument, the SimMerge convention).
 *  (2) THE FIX: the sync form dst.setCookie(url, line) — setCookieSync,
 *      no CookieCallback, no Handler, no Looper requirement — the same
 *      form the lossy fallback's 445 writes and every getCookie read
 *      proved on the very same thread. The merge's writes now ride it.
 *  (3) THE VERDICT: the sync form answers no boolean, so the set-count is
 *      a READ-BACK through dst's own getCookie — one read per distinct
 *      live (host, path), a written-but-refused row counts fail
 *      (set + fail = live). */
public class SimMerge97 {
    static int fails = 0;
    static void need(boolean ok, String what) {
        if (!ok) { fails++; System.out.println("  FAIL: " + what); }
        else System.out.println("  ok:   " + what);
    }

    /** a bare Thread's Looper state, simulated (plain Java has no
     *  android.os.Looper; a bare Thread NEVER has one — the flag rides
     *  false everywhere unless a leg arms it, exactly the clone
     *  thread's state in the real app). */
    static final ThreadLocal<Boolean> HAS_LOOPER =
            ThreadLocal.withInitial(() -> Boolean.FALSE);

    // ---- Chromium's law, transcribed (AwCookieManager) ---------------
    interface BoolCallback { void onResult(boolean ok); }

    static final class CookieCallback {
        final BoolCallback cb;
        final Object handler;   // the calling thread's handler — needs its Looper
        CookieCallback(BoolCallback cb) {
            if (cb != null) {
                if (HAS_LOOPER.get() != Boolean.TRUE) {
                    // android_webview/AwCookieManager.java, CookieCallback's
                    // constructor: new Handler() here throws on a Looper-less
                    // thread; setCookie rethrows with its own message
                    throw new IllegalStateException(
                            "new CookieCallback should be called on "
                                    + "a thread with a running Looper.");
                }
                this.cb = cb;
                this.handler = new Object();
            } else { this.cb = null; this.handler = null; }
        }
    }

    /** a mini container jar: honors Domain / Path (the RFC 6265 host +
     *  path-match laws) so a READ-BACK answers what really landed. */
    static class Jar {
        static final class Stored { boolean domain; String host, path, name, value; }
        final List<Stored> store = new ArrayList<>();
        int syncForms, callbackForms;

        void setCookieSync(String url, String line) {   // the SYNC form (setCookieSync)
            syncForms++;
            String u = url.substring(url.indexOf("://") + 3);
            String host = u.contains("/") ? u.substring(0, u.indexOf('/')) : u;
            Stored s = new Stored();
            s.host = host; s.path = "/"; s.domain = false; s.name = "?"; s.value = "";
            for (String one : line.split(";")) {
                String p = one.trim();
                int eq = p.indexOf('=');
                String k = eq > 0 ? p.substring(0, eq) : p;
                String v = eq > 0 ? p.substring(eq + 1) : "";
                if (s.name.equals("?")) { s.name = k; s.value = v; continue; }
                if (k.equalsIgnoreCase("Domain")) { s.domain = true; s.host = v; }
                else if (k.equalsIgnoreCase("Path")) s.path = v;
            }
            store.add(s);
        }

        void setCookieCallback(String url, String line, BoolCallback cb) {  // the LOOPER-DEMANDING form
            callbackForms++;
            // AwCookieManager.setCookie: the CookieCallback constructor
            // throws IllegalStateException off-Looper and setCookie rethrows
            // it ("SetCookie must be called on a thread with a running
            // Looper.") — the MERGE's own catch then counts the write fail
            CookieCallback cc = new CookieCallback(cb);
            setCookieSync(url, line);   // unreachable off-Looper (the guard threw)
            if (cb != null && cc.handler != null) cb.onResult(true);
        }

        String getCookie(String url) {
            String u = url.substring(url.indexOf("://") + 3);
            String host = u.contains("/") ? u.substring(0, u.indexOf('/')) : u;
            String path = u.contains("/") ? u.substring(u.indexOf('/')) : "/";
            StringBuilder sb = new StringBuilder();
            for (Stored s : store) {
                String sh = s.host.startsWith(".") ? s.host.substring(1) : s.host;
                boolean hostOk = s.domain
                        ? (host.equals(sh) || host.endsWith("." + sh))
                        : host.equals(s.host);
                boolean pathOk = s.path.equals("/") || path.equals(s.path)
                        || (path.startsWith(s.path) && (s.path.endsWith("/")
                            || path.charAt(s.path.length()) == '/'));
                if (hostOk && pathOk) {
                    if (sb.length() > 0) sb.append("; ");
                    sb.append(s.name).append('=').append(s.value);
                }
            }
            return sb.length() == 0 ? null : sb.toString();
        }
    }

    // ---- the merge, transcribed from CookieDb -------------------------
    static final class Row {
        String host, name, path, value;
        int secure;
    }

    static String bare(String host) { return host.startsWith(".") ? host.substring(1) : host; }

    static String urlOf(Row r) {
        return (r.secure != 0 ? "https" : "http") + "://" + bare(r.host) + "/";
    }

    static String line(Row r, String value) {
        StringBuilder sb = new StringBuilder(r.name).append('=').append(value);
        sb.append("; Path=").append(r.path == null || r.path.isEmpty() ? "/" : r.path);
        if (r.host.startsWith(".")) sb.append("; Domain=").append(r.host);
        if (r.secure != 0) sb.append("; Secure");
        return sb.toString();
    }

    /** CookieDb.copyInto's write + read-back legs, transcribed (form = sync
     *  or callback, the round's own A/B). */
    static int[] mergeWritesAndReadback(Jar dst, List<Row> live, boolean callbackForm) {
        boolean[] wrote = new boolean[live.size()];
        int threwCount = 0;
        for (int i = 0; i < live.size(); i++) {
            Row r = live.get(i);
            try {
                if (callbackForm) dst.setCookieCallback(urlOf(r), line(r, r.value), ok -> {});
                else dst.setCookieSync(urlOf(r), line(r, r.value));
                wrote[i] = true;
            } catch (Throwable ignored) {
                threwCount++;
            }
        }
        // the READ-BACK: one read per distinct live (host, path); the count
        // lands only what dst answers back
        HashSet<String> landed = new HashSet<>();
        LinkedHashSet<String> targets = new LinkedHashSet<>();
        for (Row r : live) targets.add(bare(r.host) + "|" + (r.path == null || r.path.isEmpty() ? "/" : r.path));
        for (String t : targets) {
            int bar = t.indexOf('|');
            String url = "https://" + t.substring(0, bar)
                    + (t.charAt(bar + 1) == '/' ? t.substring(bar + 1) : "/" + t.substring(bar + 1));
            String answer = dst.getCookie(url);
            if (answer == null) continue;
            for (String one : answer.split(";")) {
                int eq = one.indexOf('=');
                if (eq > 0 && !one.substring(0, eq).trim().isEmpty())
                    landed.add(t.substring(0, bar) + "|" + one.substring(0, eq).trim());
            }
        }
        int set = 0, fail = threwCount;
        for (int i = 0; i < live.size(); i++) {
            Row r = live.get(i);
            if (landed.contains(bare(r.host) + "|" + r.name)) set++;
            else if (wrote[i]) fail++;
        }
        return new int[]{set, fail};
    }

    public static void main(String[] args) throws Exception {
        // the fixture: the live rows the merge carries (the google family
        // + chess + a deep path), values already merged
        List<Row> live = new ArrayList<>();
        Row g1 = new Row(); g1.host = ".google.com"; g1.name = "__Secure-1PSID"; g1.path = "/"; g1.secure = 1; g1.value = "g1";
        Row g2 = new Row(); g2.host = ".google.com"; g2.name = "SID"; g2.path = "/"; g2.secure = 1; g2.value = "g2";
        Row ch = new Row(); ch.host = "www.chess.com"; ch.name = "session"; ch.path = "/"; ch.secure = 0; ch.value = "c1";
        Row dp = new Row(); dp.host = ".example.org"; dp.name = "pref"; dp.path = "/account"; dp.secure = 1; dp.value = "p";
        live.add(g1); live.add(g2); live.add(ch); live.add(dp);

        // THE BARE CLONE THREAD — no Looper (the real merge's own thread)
        final Throwable[] ran = {null};
        Thread t = new Thread(() -> {
            try {
                System.out.println("A. THE BETA96 CORPSE — the callback form on a Looper-less thread");
                Jar old = new Jar();
                int[] r = mergeWritesAndReadback(old, live, true);
                need(r[0] == 0 && r[1] == 4,
                        "every write threw IllegalStateException, caught per-write by the merge: "
                                + "set=0 fail=4 (the owner's field signature: set=0 fail=1785)");
                need(old.store.isEmpty() && old.callbackForms == 4,
                        "the CookieCallback constructor guard fired on every call "
                                + "(\"a thread with a running Looper\") — never a landed cookie");

                System.out.println("B. THE CONTROL — the SAME callback form on a Looper-ARMED thread lands all 4");
                HAS_LOOPER.set(Boolean.TRUE);   // the only variable that changes
                Jar armed = new Jar();
                int[] rArm = mergeWritesAndReadback(armed, live, true);
                need(rArm[0] == 4 && rArm[1] == 0,
                        "the Looper is the distinguishing variable, not the thread or the jar: "
                                + "set=4 fail=0 once armed");
                HAS_LOOPER.set(Boolean.FALSE);  // back to the bare-clone state

                System.out.println("C. THE FIX — the SYNC form lands cookies on the same Looper-less thread");
                Jar dst = new Jar();
                int[] r2 = mergeWritesAndReadback(dst, live, false);
                need(r2[0] == 4 && r2[1] == 0,
                        "the sync writes land OFF-LOOPER and the read-back counts them: set=4 fail=0");
                need(dst.syncForms == 4 && dst.callbackForms == 0,
                        "every write rode the SYNC form; the callback form is gone");
                String google = dst.getCookie("https://google.com/");
                need(google != null && google.contains("__Secure-1PSID=g1") && google.contains("SID=g2"),
                        "the google family answers back through dst's own getCookie: " + google);
                String deep = dst.getCookie("https://example.org/account");
                need(deep != null && deep.contains("pref=p"),
                        "a deep-path cookie answers through its OWN path: " + deep);

                System.out.println("D. THE READ-BACK names a refused row (never a silent loss)");
                Jar picky = new Jar() {
                    @Override void setCookieSync(String url, String line) {
                        if (line.startsWith("SID=")) { syncForms++; return; }  // accepted, silently dropped
                        super.setCookieSync(url, line);
                    }
                };
                int[] r3 = mergeWritesAndReadback(picky, live, false);
                need(r3[0] == 3 && r3[1] == 1,
                        "a written-but-refused row counts fail, set+fail = live: set=3 fail=1");
            } catch (Throwable e) {
                ran[0] = e;
            }
        }, "bolt-cookie-clone-sim");
        t.start();
        t.join(30000);
        need(ran[0] == null, "the merge legs ran clean on the bare thread (no uncaught corpse)");
        System.out.println(fails == 0 ? "ALL GREEN — SimMerge97" : "FAILURES: " + fails);
        System.exit(fails == 0 ? 0 : 1);
    }
}
