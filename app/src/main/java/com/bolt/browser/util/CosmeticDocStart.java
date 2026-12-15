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

    // ------------------------------------------------------------ v1.4.37-beta35 (P2)
    // THE TRANSFER-AD DEFUSER (the field: "the adblock still does not skip
    // the 5 second waiting and I have to press the skip button manually
    // still. Desktop ublock skips the wait and auto skips entirely").
    // WHY A DEDICATED PAYLOAD: the beta33/beta34 legs rode the ENGINE's
    // scriptlet collection (+js(prevent-setinterval, autoCloseTime)) —
    // a channel that depends on the engine being WARM when the page's
    // family arms (the cold-start race the beta34 warm sweep patched,
    // but the field still watches the countdown tick). THE LAW: the
    // defuser rides the SAME document-start registration but is built
    // WITHOUT THE ENGINE — a pure static string for the send-anywhere
    // family, armed even on a stone-cold engine, immune to every warm-up
    // race there is. THE MECHANIC (uBlock's own state, twice over):
    //   (a) the TIMER KILL — any setInterval/setTimeout whose function
    //       source mentions the countdown arrow (autoCloseTime) dies at
    //       registration: the skip row never renders, the countdown
    //       never ticks;
    //   (b) THE OVERLAY SWEEP — a bounded 60 s watcher force-removes the
    //       .TransferAd overlay at first sight (the ad mounts on user
    //       action, long after this script ran) and clicks any
    //       skip/complete control it finds — whatever timer actually
    //       drives the wait (a different chunk, a renamed class), the
    //       overlay never gates the transfer.

    /** the send-anywhere TransferAd family (the hosts the defuser rides). */
    private static final String[] TRANSFER_AD_FAMILY = {
            "send-anywhere.com", "realtimesender.com", "sendanywhere.com" };

    /** true when the base domain rides the TransferAd family. */
    public static boolean transferAdFamily(String base) {
        if (base == null || base.isEmpty()) return false;
        for (String f : TRANSFER_AD_FAMILY) if (f.equals(base)) return true;
        return false;
    }

    /** v1.4.37-beta35 (P2) — the defuser payload (its own IIFE + its own
     *  __boltTa guard, independent of the cosmetic pass's marker so a
     *  re-registration of the full payload never skips the defuser's
     *  first run on a cold-armed document). Empty string never — the
     *  family check is the caller's. */
    public static String transferAdDefuserJs() {
        return "(function(){try{"
                + "if(window.__boltTa)return;window.__boltTa=1;"
                + "var N='autoclosetime';"
                + "var oi=window.setInterval,ot=window.setTimeout;"
                + "window.setInterval=function(f,ms){try{"
                + "if(String(f).toLowerCase().indexOf(N)>=0)return 0;}catch(e){}"
                + "return oi(f,ms);};"
                + "window.setTimeout=function(f,ms){try{"
                + "if(String(f).toLowerCase().indexOf(N)>=0)return 0;}catch(e){}"
                + "return ot(f,ms);};"
                + "function kill(){try{"
                + "var els=document.querySelectorAll('.TransferAd,[class*=\\\"TransferAd\\\"],[class*=\\\"transferad\\\"]');"
                + "for(var i=0;i<els.length;i++){var e=els[i];"
                + "try{var sk=e.querySelector('[class*=\"skip\" i],[class*=\"complete\" i],button');"
                + "if(sk)sk.click();}catch(x){}"
                + "try{e.parentNode&&e.parentNode.removeChild(e);}catch(x){}}"
                + "}catch(e){}}"
                + "try{if(document.readyState==='loading'){"
                + "document.addEventListener('DOMContentLoaded',"
                + "function(){try{ot(kill,0);}catch(e){}},true);"
                + "}else kill();}catch(e){}"
                + "var c=0;var iv=oi(function(){try{kill();}catch(e){}"
                + "if(++c>=120){try{window.clearInterval(iv);}catch(e){}}},500);"
                + "}catch(e){}})();";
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
