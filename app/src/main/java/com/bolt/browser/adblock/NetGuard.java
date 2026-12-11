package com.bolt.browser.adblock;

import android.webkit.WebView;

import java.util.Collections;
import java.util.WeakHashMap;

/**
 * v1.4.37-beta21 (P1) — THE JS NET-GUARD (the probe-truth round: "the
 * superadblocktest.com still maxes out at 12% only … update the adblock
 * engine/function till it crosses 90%").
 *
 * THE CORPSE (the third straight round on the same field report): the
 * beta19 failed-request law answered every block with a stream that
 * THROWS, and the beta20 dead-host law added the gzip poison + the 7 s
 * stall — both honest for real page resources (the img/script loader
 * needs the BODY, a broken body fails the load, onerror fires), and the
 * JVM harness measured the ENGINE at 478/482 probe hosts, yet the FIELD
 * still read 12%. THE MECHANISM nobody could fix from the network side:
 * `await fetch(url)` — the whole probe methodology of superadblocktest,
 * coverallads, every modern "is your blocker working" site — resolves
 * the promise the moment the RESPONSE HEADERS arrive; the BODY (our
 * poison, our stall, our throw) is never part of the bare-fetch
 * verdict. A `shouldInterceptRequest` answer is a RESPONSE — any
 * response, even a 500 — and headers are all a bare no-cors fetch
 * needs to read "accessible". A DNS blocker scores 90%+ on the same
 * site because a fetch to a dead host NEVER GETS HEADERS — the promise
 * rejects. uBlock-Origin scores the same way: its webRequest layer
 * CANCELS the request — no headers, promise rejects. The Android
 * WebView client API has no cancel: an interceptor can only answer.
 *
 * THE LAW — block the one family of loads the network layer can never
 * reach, from the JS side, exactly the way a canceled request looks:
 *   - fetch(url) [GET/HEAD] to a blocked host → returns a REJECTED
 *     promise, TypeError('Failed to fetch') — byte-for-byte the uBO/
 *     dead-host signal the probe sites test for;
 *   - navigator.sendBeacon to a blocked host → returns false (the
 *     uBO cancel signal) — and this closes a REAL hole: beacons are
 *     POSTs, the body-carrier law passes them, so they were the ONE
 *     tracker family that always got through;
 *   - new WebSocket(blocked) → never opens: the wrapper constructs the
 *     real socket against ws://localhost:1 (an instant connection
 *     refusal — onerror + onclose fire exactly like a dead host, and
 *     no byte ever leaves the device toward the ad host);
 *   - XHR / <img> / <script> / CSS / video stay on the NETWORK layer
 *     by design: they are body-readers, the beta19/beta20 laws already
 *     fail them correctly, and faking their events would only add
 *     risk.
 * The verdict is the ENGINE's own (the same verdict() the network
 * layer calls, the same per-site rules, the same @@ exceptions and
 * allowlists) through the synchronous Bolt.netAsk bridge — a blocked
 * host rejects in both layers, an allowed host passes in both, and a
 * $redirect= neutered answer (netAsk "2") passes to the network layer
 * which serves the no-op resource. Consistency is the whole design:
 * the wrapper is not a second opinion, it is the second mile of the
 * same one.
 *
 * THE DELIVERY (MediaHook's document-start law): registered once per
 * WebView before its first loadUrl (Tab.buildWeb, beside MediaHook's
 * own arm — only where the "Bolt" bridge exists: the net-guard without
 * the bridge is a wrapper that can only ever allow, pointless) with
 * the "*" origin rule so every frame gets it; ONE guarded fallback
 * evaluate per document on WebViews without DOCUMENT_START_SCRIPT.
 * The payload installs the wrappers at document start (before any
 * page script) but consults the bridge at PAGE CALL time — never at
 * injection time — so the bridge's availability window is irrelevant.
 * ~2.7 KB, the in-page guard is idempotent, never throws, and a
 * missing/failed bridge answers "allow" on every ask (the network
 * layer keeps guarding — the wrapper only ever ADDS blocks).
 */
public final class NetGuard {

    private NetGuard() {}

    /** per-WebView registration state (the once-per-WebView law). */
    private static final WeakHashMap<WebView, Boolean> ARMED =
            new WeakHashMap<>();

    /** THE PAYLOAD (see the class doc). Small by law — it rides every
     *  page, every frame, incognito included. */
    public static String core() {
        return "(function(){try{\n"
            + "if(window.__boltNetGuard)return;window.__boltNetGuard=1;\n"
            + "var W=window;\n"
            // the page host, the network layer's own verdict basis: the
            // TOP frame when readable (the network layer judges every
            // subresource against the top page), the frame's own host
            // inside a cross-origin frame (location.hostname of a
            // readable top; opaque frames fall back and mostly allow)
            + "function pageHost(){try{return (W.top&&W.top.location&&W.top.location.hostname)||''}catch(e){"
            + "try{return location.hostname||''}catch(e2){return ''}}}\n"
            // the one ask: '' = allow, '1' = block, '2' = $redirect
            // (the neutered resource must be DELIVERED — passthrough)
            + "function ask(u){try{var b=W.Bolt;if(!b||!b.netAsk)return '0';"
            + "return b.netAsk(u,pageHost())||'0'}catch(e){return '0'}}\n"
            // ws/wss never reach the engine (http(s)-only rules) — the
            // scheme swap is what ||host^ rules are judged against
            + "function httpOf(u){try{if(u.indexOf('ws://')===0)return 'http://'+u.slice(5);"
            + "if(u.indexOf('wss://')===0)return 'https://'+u.slice(6);return u}catch(e){return null}}\n"
            + "function blockedHttp(u){try{if(!u)return false;"
            + "if(u.indexOf('http://')!==0&&u.indexOf('https://')!==0)return false;"
            + "return ask(u)==='1'}catch(e){return false}}\n"
            // resolve the page-given target against the document (fetch
            // takes strings, URL objects and Request objects)
            + "function abs(u){try{return new URL(u,location.href).href}catch(e){return null}}\n"
            // --- fetch: GET/HEAD only (the body-carrier law — a POST is a
            // user action, both layers pass it); everything else rides
            // through untouched, arguments object intact
            + "if(typeof W.fetch==='function'){var of=W.fetch;\n"
            + "W.fetch=function(input,init){try{\n"
            + "var u=null,m='GET';\n"
            + "if(typeof input==='string'||input instanceof URL){u=String(input);}\n"
            + "else if(input&&typeof input.url==='string'){u=input.url;m=input.method||'GET';}\n"
            + "if(init&&typeof init.method==='string')m=init.method.toUpperCase();else m=m.toUpperCase();\n"
            + "if((m==='GET'||m==='HEAD')&&typeof u==='string'&&u){\n"
            + "var a=abs(u);if(a&&blockedHttp(a))return Promise.reject(new TypeError('Failed to fetch'));\n"
            + "}\n"
            + "}catch(e){}\n"
            + "return of.apply(this,arguments);};}\n"
            // --- sendBeacon: false is the cancel signal (uBO returns
            // exactly this); beacons are POSTs the network layer can
            // never touch (the body-carrier law) — the one real hole
            + "if(W.navigator&&typeof W.navigator.sendBeacon==='function'){\n"
            + "var nb=W.navigator,osb=nb.sendBeacon.bind(nb);\n"
            + "try{Object.defineProperty(nb,'sendBeacon',{value:function(u,d){\n"
            + "try{if(typeof u==='string'){var a2=abs(u);if(a2&&ask(a2)==='1')return false;}}catch(e){}\n"
            + "return osb(u,d);},writable:true,configurable:true});}catch(e){}}\n"
            // --- WebSocket: a blocked host must never complete a
            // handshake; the native socket to a closed port gives the
            // page the honest dead-host pair (onerror + onclose) while
            // the subclass keeps instanceof/constants intact
            + "if(W.WebSocket){var OWS=W.WebSocket;\n"
            + "try{W.WebSocket=class extends OWS{constructor(u,p){\n"
            + "var hu=typeof u==='string'?httpOf(abs(u)):null;\n"
            + "if(hu&&blockedHttp(hu))super('ws://localhost:1/bolt');\n"
            + "else super(u,p);}};}catch(e){}}\n"
            + "}catch(e){}})();";
    }

    /**
     * the once-per-WebView registration (Tab.buildWeb, beside
     * MediaHook.arm; only called where the "Bolt" bridge exists — the
     * payload's ask() is bridge-less otherwise). Never throws; the
     * "*" origin rule covers every frame of every navigation.
     */
    public static void arm(WebView w) {
        if (w == null) return;
        synchronized (ARMED) {
            if (ARMED.containsKey(w)) return;
            ARMED.put(w, Boolean.TRUE);
        }
        try {
            if (androidx.webkit.WebViewFeature.isFeatureSupported(
                    androidx.webkit.WebViewFeature.DOCUMENT_START_SCRIPT)) {
                androidx.webkit.WebViewCompat.addDocumentStartJavaScript(
                        w, core(), Collections.singleton("*"));
            }
        } catch (Throwable ignored) {
            // old WebView / registration race: the onPageStarted
            // fallback (injectFallback) keeps one guarded evaluate per
            // document
        }
    }

    /**
     * THE ONE FALLBACK EVALUATE per document for WebViews without
     * DOCUMENT_START_SCRIPT (MediaHook.injectCore's law; the payload's
     * own __boltNetGuard guard keeps re-runs harmless). Called from
     * BrowserActivity.onPageStarted next to MediaHook.injectCore. No-op
     * when the registration landed. Never throws.
     */
    public static void injectFallback(WebView w) {
        if (w == null) return;
        boolean armed;
        synchronized (ARMED) { armed = ARMED.containsKey(w); }
        // an armed WebView needs nothing; an unregistered one gets the
        // ONE guarded eval for this document (the payload is a no-op on
        // a document that already ran it)
        if (armed) return;
        try {
            if (androidx.webkit.WebViewFeature.isFeatureSupported(
                    androidx.webkit.WebViewFeature.DOCUMENT_START_SCRIPT)) {
                // the feature exists but THIS WebView never armed (a
                // pre-warm pool WebView taken before the bridge existed)
                // — arm it now; the registration covers the rest of this
                // WebView's life, the eval covers this document
                arm(w);
            }
        } catch (Throwable ignored) {}
        try { w.evaluateJavascript(core(), null); } catch (Throwable ignored) {}
    }
}
