package com.bolt.browser.util;

import android.webkit.WebView;

import java.util.Collections;
import java.util.HashMap;
import java.util.HashSet;
import java.util.Set;
import java.util.WeakHashMap;

/**
 * v1.4.37 wip5 (P3) — THE COSMETIC DOCUMENT-START REGISTRATION (the
 * second-strike mechanism switch: youtube's inj=4→6→9 climb with the
 * async consult racing the commit door — the fix MUST be a new
 * mechanism, not tuned constants).
 *
 * THE CORPSE (BrowserActivity of beta4): the cosmetic payload rode TWO
 * Java doors (onPageCommitVisible's "commit" + onPageFinished's
 * "finish" backstop), each sending a ~45 B async CONSULT through
 * evaluateJavascript whose answer gated the ~32 KB payload. Between a
 * commit and its finish the SAME document consulted twice; a consult
 * answer landing after the next door's in-flight check meant BOTH
 * doors injected (the field's "cosmetic skip door=finish pending=
 * consult" then "cosmetic inject" at BOTH commit and finish; google
 * 575 B twice; the youtube climb).
 *
 * THE NEW MECHANISM: the payload rides the EXISTING document-start
 * registration path (FrameHooks.arm's shape — androidx.webkit
 * DOCUMENT_START_SCRIPT) registered PER HOST FAMILY at the load doors.
 * Chromium injects a document-start script ONCE per NEW document by
 * contract — same-document (pushState) SPA hops inherit the DOM (the
 * injected style persists) and NEVER re-run the script. Java NEVER
 * evaluates the payload again: no consult, no commit door, no finish
 * door — the ~32 KB payload never rides an evaluateJavascript call.
 * The in-page idempotent guard (the style-id replace + the
 * window.__boltCosmeticArmed marker — the beta3 P5 shape, preserved
 * here as belt) makes even a re-registration a cheap no-op IN PAGE.
 *
 * The per-host CSS cache stays on the Java side (the (host,
 * list-generation) key — BrowserActivity.adblockCssFor): the payload is
 * rebuilt only when the host or the list generation changes, and a
 * host family's script registers ONCE per WebView (repeat
 * addDocumentStartJavaScript calls flush the back-forward cache, so
 * the signature cache refuses them).
 *
 * Old WebViews without DOCUMENT_START_SCRIPT degrade honestly: one
 * diag names it (the caller's), and the cosmetic hiding is absent —
 * the ad-block NETWORK pass still ran; no fallback eval exists (the
 * task's law: Java never evaluates the payload again).
 */
public final class CosmeticDocStart {

    /** per-WebView registered signatures: base domain -> the script
     *  HANDLE + the payload length it carries (a re-registration only
     *  when the base or the payload changes; the handle owns the
     *  removal of the registration it replaced — the beta32 stale-script
     *  law). */
    private static final WeakHashMap<WebView, HashMap<String, ScriptHandle>>
            ARMED = new WeakHashMap<>();

    /** v1.4.37-beta32 (P2) — one registration's identity: the handle +
     *  the payload length it was armed with. */
    private static final class ScriptHandle {
        final androidx.webkit.ScriptHandler handle;
        final int len;
        ScriptHandle(androidx.webkit.ScriptHandler h, int len) {
            this.handle = h; this.len = len;
        }
    }

    private CosmeticDocStart() {}

    /** the DOCUMENT_START_SCRIPT feature (the same gate FrameHooks
     *  rides; false = the honest degradation). */
    public static boolean featureSupported() {
        try {
            return androidx.webkit.WebViewFeature.isFeatureSupported(
                    androidx.webkit.WebViewFeature.DOCUMENT_START_SCRIPT);
        } catch (Throwable t) {
            return false;
        }
    }

    /**
     * the origin rules for a host family: the exact host + the base
     * domain's wildcard (subdomains + apex), both schemes — a redirect
     * inside the family (m.youtube.com <-> www.youtube.com) never
     * misses. Never throws; an empty set is replaced by "*" is NOT done
     * on purpose (a payload must never leak beyond its family).
     */
    public static Set<String> rulesFor(String host, String base) {
        Set<String> out = new HashSet<>();
        try {
            if (host != null && !host.isEmpty()) {
                out.add("https://" + host);
                out.add("http://" + host);
            }
            if (base != null && !base.isEmpty() && !base.equals(host)) {
                out.add("https://*." + base);
                out.add("http://*." + base);
            } else if (base != null && !base.isEmpty()) {
                out.add("https://*." + base);
                out.add("http://*." + base);
            }
        } catch (Throwable ignored) {}
        if (out.isEmpty()) return null;
        return out;
    }

    /**
     * the payload: the in-page idempotent guard (the window marker + the
     * style-id REPLACE, never stack — the beta3 P5 shape) wrapping the
     * host's cosmetic CSS and the bounded :has-text() procedural pass
     * (the proc carries its own observer + guard and is document-start
     * safe: it sweeps as the DOM arrives). Never throws.
     * v1.4.37-beta18 (P5): the uBO SCRIPTLET runtime rides the same one
     * script (the 3-arg form); the 2-arg legacy shape keeps working
     * for any older caller.
     */
    public static String buildPayload(String css, String proc) {
        return buildPayload(css, proc, "");
    }

    public static String buildPayload(String css, String proc, String scriptlets) {
        try {
            StringBuilder sb = new StringBuilder("(function(){try{");
            sb.append("if(window.__boltCosmeticArmed)return;");
            sb.append("window.__boltCosmeticArmed=1;");
            if (css != null && !css.isEmpty()) {
                String safe = css.replace("\\", "\\\\")
                        .replace("'", "\\'").replace("\n", "\\n");
                sb.append("var d=document,s=d.getElementById('bolt-adcss');")
                        .append("if(!s){s=d.createElement('style');")
                        .append("s.id='bolt-adcss';")
                        .append("(d.head||d.documentElement).appendChild(s);}")
                        .append("s.textContent='").append(safe).append("';");
            }
            if (proc != null && !proc.isEmpty()) sb.append(proc);
            if (scriptlets != null && !scriptlets.isEmpty()) sb.append(scriptlets);
            sb.append("}catch(e){}})();");
            return sb.toString();
        } catch (Throwable t) {
            return "";
        }
    }

    /**
     * register the payload as a document-start script on this WebView
     * for the host family. Returns TRUE when a NEW registration
     * happened (the caller's diag row), false when the family already
     * rides (or the feature is unsupported — the honest degradation).
     * Any thread (AwContents owns the threading; FrameHooks.arm's law).
     * v1.4.37-beta32 (P2) — THE STALE-SCRIPT KILL: addDocumentStart-
     * JavaScript ADDS; nothing about a repeat call replaces the older
     * script — every payload change (the dark preseed riding or leaving
     * the registration on a dark toggle) stacked ANOTHER script on the
     * WebView, forever (for that WebView's life). The dark-OFF corpse:
     * the stale ON-era script kept injecting bolt-darkcss at EVERY
     * document start — the commit-pass clear fought it per page and
     * the FIRST-PAINT window stayed inverted on every OFF-state load
     * (the field: "tds lightmode still shows black text on dark
     * background"). THE LAW: the previous registration is REMOVED the
     * instant the payload changes (the ScriptHandler the add returns);
     * exactly ONE script per host family rides a WebView at any time.
     */
    public static boolean arm(WebView w, String host, String base,
            String payload) {
        if (w == null || payload == null || payload.isEmpty()) return false;
        if (!featureSupported()) return false;
        if (host == null || host.isEmpty()) return false;
        String sig = base == null ? host : base;
        androidx.webkit.ScriptHandler toRemove = null;
        synchronized (ARMED) {
            HashMap<String, ScriptHandle> sigs = ARMED.get(w);
            if (sigs == null) {
                sigs = new HashMap<>();
                ARMED.put(w, sigs);
            }
            ScriptHandle prev = sigs.get(sig);
            if (prev != null && prev.len == payload.length()) return false;
            if (prev != null) {
                toRemove = prev.handle;
                sigs.remove(sig);
            }
        }
        try {
            if (toRemove != null) {
                try { toRemove.remove(); } catch (Throwable ignored) {}
                try {
                    com.bolt.browser.util.Diag.log(w.getContext(),
                            "cosmetic docstart swap host=" + sig);
                } catch (Throwable ignored) {}
            }
            Set<String> rules = rulesFor(host, base);
            if (rules == null) return false;
            androidx.webkit.ScriptHandler h =
                    androidx.webkit.WebViewCompat.addDocumentStartJavaScript(
                            w, payload, rules);
            if (h == null) return false;
            synchronized (ARMED) {
                HashMap<String, ScriptHandle> sigs = ARMED.get(w);
                if (sigs != null) sigs.put(sig, new ScriptHandle(h, payload.length()));
            }
            return true;
        } catch (Throwable ignored) {
            return false;
        }
    }
}
