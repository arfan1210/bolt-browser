package com.bolt.browser.adblock;

import java.nio.charset.Charset;
import java.util.List;
import java.util.Locale;
import java.util.Set;
import java.util.concurrent.ConcurrentHashMap;

/**
 * v1.4.37-beta90 — SITE COMPATIBILITY FOR THE SHIELD. Pure Java (no android
 * imports) so scripts/test_shield_compat.py can run it on a desktop JDK.
 *
 * 1) STEALTH SITES (anti-adblock walls): a blocked subresource is answered
 *    with an EMPTY SUCCESS instead of a failure, so onerror / fetch-reject
 *    probes see nothing. No ad content loads. Built in for the UpFiles
 *    family; the user adds any other site with a "!stealth" line in that
 *    site's Custom filters.
 * 2) CAPTCHAS: challenge requests are never blocked, and a site that showed
 *    a challenge gets no LIST scriptlets for the rest of the session.
 */
public final class ShieldCompat {

    private ShieldCompat() {}

    public static final String STEALTH_RULE = "!stealth";

    public static boolean hasStealthRule(List<String> siteRules) {
        if (siteRules == null) return false;
        for (String r : siteRules) {
            if (r != null && STEALTH_RULE.equalsIgnoreCase(r.trim())) return true;
        }
        return false;
    }

    /** hosts an UpFiles-family page needs for real: its wait ladder is
     *  driven by them (AdGuard excepts the same two ad hosts; vhit.io is
     *  the script whose verdict the native wall patch rewrites). */
    private static final String[] UPFILES_NEEDS = {
            "vhit.io", "orbsdiacle.com", "adsboosters.xyz" };

    public static boolean upfilesNeedsReal(String reqHost) {
        return under(reqHost, UPFILES_NEEDS);
    }

    private static boolean under(String host, String[] list) {
        if (host == null || host.isEmpty()) return false;
        String h = host.toLowerCase(Locale.US);
        for (String d : list) if (h.equals(d) || h.endsWith("." + d)) return true;
        return false;
    }

    // ---------------------------------------------------------- captchas

    private static String hostOf(String url) {
        int a = url.indexOf("://");
        if (a < 0) return "";
        int from = a + 3, end = url.length();
        for (int i = from; i < end; i++) {
            char c = url.charAt(i);
            if (c == '/' || c == '?' || c == '#') { end = i; break; }
        }
        String h = url.substring(from, end);
        int at = h.lastIndexOf('@');
        if (at >= 0) h = h.substring(at + 1);
        int colon = h.indexOf(':');
        return colon >= 0 ? h.substring(0, colon) : h;
    }

    private static String pathOf(String url) {
        int a = url.indexOf("://");
        if (a < 0) return "";
        int s = url.indexOf('/', a + 3);
        if (s < 0) return "/";
        int e = url.length();
        int q = url.indexOf('?', s);
        if (q >= 0) e = q;
        int f = url.indexOf('#', s);
        if (f >= 0 && f < e) e = f;
        return url.substring(s, e);
    }

    private static boolean googleCaptchaHost(String h) {
        return h.equals("google.com") || h.equals("www.google.com")
                || h.equals("www.gstatic.com");
    }

    /** captcha traffic that lives on a shared host, so only the PATH can
     *  name it (the host-wide list is FilterEngine.isCaptchaHost). */
    public static boolean isCaptchaPath(String url) {
        if (url == null) return false;
        String u = url.toLowerCase(Locale.US);
        String p = pathOf(u);
        if (p.startsWith("/cdn-cgi/challenge-platform/")) return true;
        return p.startsWith("/recaptcha/") && googleCaptchaHost(hostOf(u));
    }

    /** a request that means a challenge is really ON the page. Cloudflare's
     *  passive /jsd/ beacon is deliberately not a signal. */
    public static boolean isChallengeSignal(String url) {
        if (url == null) return false;
        String u = url.toLowerCase(Locale.US);
        String h = hostOf(u), p = pathOf(u);
        if (under(h, new String[]{ "challenges.cloudflare.com", "hcaptcha.com",
                "arkoselabs.com", "funcaptcha.com", "geetest.com",
                "captcha-delivery.com" })) return true;
        if (p.startsWith("/cdn-cgi/challenge-platform/"))
            return p.indexOf("/jsd/") < 0;
        return googleCaptchaHost(h) && p.startsWith("/recaptcha/")
                && (p.endsWith("/anchor") || p.endsWith("/bframe"));
    }

    // v1.4.37-beta103 (P1) — API-24-safe set (ConcurrentHashMap.newKeySet is API 26+)
    private static final Set<String> CAPTCHA_PAGES =
            java.util.Collections.newSetFromMap(new ConcurrentHashMap<String, Boolean>());

    /** @return true the first time this site shows a challenge. */
    public static boolean noteRequest(String pageBase, String url) {
        if (pageBase == null || pageBase.isEmpty() || CAPTCHA_PAGES.contains(pageBase))
            return false;
        return isChallengeSignal(url) && CAPTCHA_PAGES.add(pageBase);
    }

    public static boolean captchaSeen(String pageBase) {
        return pageBase != null && CAPTCHA_PAGES.contains(pageBase);
    }

    // ------------------------------------------------------------- stubs

    /** typeName = FilterEngine.Type name. */
    public static String stubMime(String typeName) {
        if ("IMAGE".equals(typeName)) return "image/gif";
        if ("STYLESHEET".equals(typeName)) return "text/css";
        if ("SUBDOC".equals(typeName)) return "text/html";
        if ("FONT".equals(typeName)) return "font/woff2";
        if ("MEDIA".equals(typeName)) return "video/mp4";
        // scripts AND untyped fetch/XHR (an empty body satisfies both)
        return "application/javascript";
    }

    /** a transparent 1x1 GIF (java.util.Base64 needs API 26; minSdk is 24). */
    private static final byte[] GIF_1X1 = {
            'G','I','F','8','9','a', 1,0, 1,0, (byte)0x80,0,0, 0,0,0,
            (byte)0xff,(byte)0xff,(byte)0xff, 0x21,(byte)0xf9,4,1,0,0,0,0,
            0x2c,0,0,0,0, 1,0,1,0,0, 2,1,0x44,0,0x3b };

    public static byte[] stubBody(String typeName, String url) {
        if ("IMAGE".equals(typeName)) return GIF_1X1.clone();
        String s = "";
        if ("SUBDOC".equals(typeName)) {
            s = "<!DOCTYPE html><html><head></head><body></body></html>";
        } else if (url != null) {
            String p = pathOf(url.toLowerCase(Locale.US));
            // the few libraries whose callers test for a global
            if (p.endsWith("/adsbygoogle.js")) {
                s = "window.adsbygoogle=window.adsbygoogle||[];"
                        + "window.adsbygoogle.loaded=true;"
                        + "window.adsbygoogle.push=function(){};";
            } else if (p.endsWith("/apstag.js")) {
                s = "window.apstag={init:function(){},setDisplayBids:function(){},"
                        + "fetchBids:function(c,f){if(f)f([]);},targetingKeys:function(){return[];}};";
            }
        }
        return s.getBytes(Charset.forName("UTF-8"));
    }
}
