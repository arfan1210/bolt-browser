package com.bolt.browser.util;

import android.content.Context;
import android.net.Uri;

/**
 * v1.4.37-beta77 — THE REDIRECT-CHAIN COLLAPSE (the brain's beta77 brief,
 * the repo-head 6a643bd analysis, riding the owner's own beta76 field log:
 * a google-result tap rode google /url?q= -> www.youtube.com ->
 * m.youtube.com — THREE documents, three progress-bar runs, the "the
 * second reloads give the illusion that bolt is not loading as fast"
 * complaint; the 'late nav 1052 ms' the tap-drop diagnostic read as a
 * miss was the CHAIN resolving, not a dropped touch). Via's own answer is
 * mobile-URL handling: unwrap the search indirection + rewrite the known
 * desktop->mobile hosts so ONE tap = ONE direct load = ONE bar.
 *
 * THE UA EVIDENCE (the hands' verification against the live tree, on the
 * record against the brief's UA-parity hypothesis): Bolt ALREADY sends the
 * MOBILE Chrome UA for every default tab (uaIndex 0 -> PasskeyCompat
 * .chromeUa(), "Linux; Android 10; K ... Mobile Safari" — read in the
 * live code, not prose). The www->m hop is youtube's OWN server redirect
 * FOR that mobile UA; a desktop UA would get www directly with NO hop at
 * all. So a UA change cannot remove the hop — the client-side rewrite
 * (this class) is the parity Via actually ships, minus the round-trip.
 *
 * THE GUARDS (the site-break law, every one probe-pinned):
 *  - unwrap ONLY an absolute http(s) target (the open-redirect guard: a
 *    non-web scheme or a search string stays wrapped, untouched);
 *  - rewrite ONLY the curated host set (www.youtube.com this round — the
 *    field-proven hop; the widen-never-blind law);
 *  - a site the user set to DESKTOP is NEVER rewritten (the per-site
 *    desktop toggle owns the layout choice — the same siteBool key
 *    Tab.applyUaFor reads);
 *  - every other door (adult filter, 3rd-party block, tracker cleaner,
 *    per-site noJs) still runs — the callers re-run the whole normal
 *    navigation flow on the TRANSFORMED url, so the doors judge the REAL
 *    target, never the indirection.
 */
public final class Redirects {

    private Redirects() {}

    /**
     * THE GOOGLE REDIRECT UNWRAP: a google search-result indirection link
     * (base domain google.<tld>, path /url) carries the real target in the
     * q= param (the classic /url?q=https://... shape) or the url= param
     * (the sa=t variant). Returns the absolute http(s) target when the
     * shape matches and the target parses to a real http(s) URL; null
     * otherwise (the caller falls through to the normal flow — the link
     * then rides the server's own 302, the belt the monotonic bar covers).
     * ONE level, honestly: a target that is itself another google /url
     * link is not re-unwrapped (the belt covers the rare double wrap).
     */
    public static String unwrapGoogle(String url) {
        try {
            if (url == null) return null;
            if (!(url.startsWith("http://") || url.startsWith("https://"))) return null;
            Uri u = Uri.parse(url);
            String host = u.getHost();
            if (host == null || host.isEmpty()) return null;
            // the google family by BASE domain (google.com, google.co.uk,
            // google.com.bd — every SERP regional host); googleusercontent
            // and googleapis never match ("google." prefix + the dot).
            String base = Fx.baseDomain(host);
            if (base == null || base.isEmpty() || !base.startsWith("google.")) return null;
            String path = u.getPath();
            if (path == null || !path.equals("/url")) return null;
            String target = u.getQueryParameter("q");
            if (target == null || target.isEmpty()) {
                target = u.getQueryParameter("url");
            }
            if (target == null || target.isEmpty()) return null;
            // THE OPEN-REDIRECT GUARD: only an absolute http(s) target ever
            // loads directly (a search string, a relative path, or any
            // other scheme stays wrapped — the WebView's own doors then
            // handle the server's honest redirect).
            if (!(target.startsWith("http://") || target.startsWith("https://"))) return null;
            Uri t = Uri.parse(target);
            String th = t.getHost();
            if (th == null || th.isEmpty()) return null;
            return target;
        } catch (Throwable th) {
            return null;
        }
    }

    /**
     * THE MOBILE-URL REWRITE: the curated desktop->mobile host set (the
     * field-proven www.youtube.com -> m.youtube.com hop this round — the
     * server 302s the mobile UA there anyway; the rewrite removes the
     * round-trip + the second docstart). Returns the rewritten URL, or
     * null when the host is not in the set / the site is set to DESKTOP /
     * the URL is not http(s). The DESKTOP-PREF GUARD reads the exact
     * siteBool key Tab.applyUaFor reads (exact-host-first with the base
     * fallback), so a desktop-forced site and the rewrite can never
     * disagree about the layout the user chose.
     */
    public static String mobileRewrite(Context c, String url) {
        try {
            if (url == null) return null;
            if (!(url.startsWith("http://") || url.startsWith("https://"))) return null;
            Uri u = Uri.parse(url);
            String host = u.getHost();
            if (host == null || host.isEmpty()) return null;
            String to = null;
            if ("www.youtube.com".equals(host)) to = "m.youtube.com";
            if (to == null) return null;
            // THE DESKTOP-PREF GUARD: the per-site desktop toggle owns the
            // layout — a site set to desktop is never rewritten.
            try {
                if (c != null && Prefs.get(c).siteBool(host, "desktop", false)) {
                    return null;
                }
            } catch (Throwable ignored) {}
            return swapHost(url, host, to);
        } catch (Throwable th) {
            return null;
        }
    }

    /**
     * The raw-URL host swap: scheme://authority -> scheme://newHost with
     * the path/query/fragment bytes untouched (no Uri decode/re-encode
     * roundtrip that could re-encode a param value). The authority must
     * match the expected host exactly (case-insensitively); userinfo- or
     * port-carrying authorities never match and stay unwritten (the
     * server's own redirect covers them — the belt).
     */
    private static String swapHost(String url, String fromHost, String toHost) {
        try {
            int s = url.indexOf("://");
            if (s < 0) return null;
            int h = s + 3;
            int e = url.length();
            for (int i = h; i < url.length(); i++) {
                char ch = url.charAt(i);
                if (ch == '/' || ch == '?' || ch == '#') { e = i; break; }
            }
            String authority = url.substring(h, e);
            if (!authority.equalsIgnoreCase(fromHost)) return null;
            return url.substring(0, h) + toHost + url.substring(e);
        } catch (Throwable th) {
            return null;
        }
    }
}
