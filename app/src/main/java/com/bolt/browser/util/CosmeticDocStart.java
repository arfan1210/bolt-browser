package com.bolt.browser.util;

import android.webkit.WebView;

import java.util.Collections;
import java.util.HashMap;
import java.util.HashSet;
import java.util.LinkedHashMap;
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
     *  HANDLE + payload length/hash (length alone is not identity) (a re-registration only
     *  when the base or the payload changes; the handle owns the
     *  removal of the registration it replaced — the beta32 stale-script
     *  law).
     *  v1.4.37-beta82 — THE REGISTRATION CAP (the field: "adblock made the
     *  browsing experience slower"): the map is per WebView and grew with
     *  EVERY site family the tab ever visited — a tab's WebView could carry
     *  a hundred document-start registrations, and Chromium asks every one
     *  of them about every new document. The map is now an access-ordered
     *  LRU of {@link #ARM_CAP} families; the eldest registration is
     *  REMOVED when the cap is passed (the handle's own remove()), so a
     *  long-lived tab keeps the families it really uses and nothing else.
     *  Re-visiting an evicted family re-registers it on its next load. */
    private static final WeakHashMap<WebView, LinkedHashMap<String, ScriptHandle>>
            ARMED = new WeakHashMap<>();

    /** the per-WebView registration cap (see ARMED). */
    private static final int ARM_CAP = 12;

    /** v1.4.37-beta32 (P2) — one registration's identity: the handle +
     *  the payload length it was armed with. */
    private static final class ScriptHandle {
        final androidx.webkit.ScriptHandler handle;
        final int len;
        final int hash;
        ScriptHandle(androidx.webkit.ScriptHandler h, String payload) {
            this.handle = h;
            this.len = payload.length();
            this.hash = payload.hashCode();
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
    // v1.4.37-beta36 (P1) — THE TRANSFER-AD COMPLETION SPOOF (the field:
    // "Send anywhere now fails to send or receive files as the ad to allow
    // me to move on does not load at all. Even with shield off").
    //
    // THE CORPSE (beta35's own defuser): it armed with NO shield gate (it
    // broke the transfer even shield-OFF) and its MECHANIC was
    // timer-kill + force-remove: a KILLED countdown can never reach
    // autoCloseTime -> onComplete NEVER fires -> the ad-gated transfer
    // STALLS forever (the exact field corpse).
    //
    // THE LIVE-BUNDLE TRUTH (read from the live send-anywhere index JS,
    // 2026-12-15): the unlock is window.dawin3.initAd({callback:
    // {onAdVideoComplete: this.onComplete, ...}}) — the page's own
    // ad-completion callback chain, and with the shield ON the dawin
    // script itself never loads (the tunnel refuses vplayer.dawin.tv),
    // so nothing ever calls it. THE SPOOF (uBlock's ad-gate bypass,
    // deterministic): (a) a pre-page window.dawin3 stub whose initAd
    // answers onAdVideoComplete INSTANTLY; (b) a script-load spoof — the
    // blocked ad-player <script>'s 'load' listener can never fire, so it
    // runs NOW (the page's own displayDawin chain reaches the stub);
    // (c) THE INSTANCE BELT — if a .TransferAd still lives, the React
    // fiber walk from the live DOM node calls the component's own
    // onComplete() (no DOM removal, no timer kill — the page's own
    // unlock, invoked early). The caller gates the whole payload behind
    // the shield: shield-OFF arms NOTHING (the real ad loads and
    // completes on its own — the honest path).
    /** the send-anywhere TransferAd family (the hosts the defuser rides). */
    private static final String[] TRANSFER_AD_FAMILY = {
            "send-anywhere.com", "realtimesender.com", "sendanywhere.com" };

    // ------------------------------------------------------------ v1.4.37-beta80
    // THE UPFILES WALL DOOR (the field: "the adblock still messes up the
    // upfilesgo.com downloads and does not let me do the captcha and does
    // nothing when I click the click here to continue").
    //
    // THE MECHANISM (read from AdGuard's live report on upfilesgo.com,
    // 2026-12-19, issue 250211): the site's /_v/s.js detector writes
    // window.vhit and its detectAdblock() verdict drives
    // data-ladder-state="walled". While walled the ladder never shows the
    // captcha step and the continue control does nothing. The generic
    // set-constant rule lost the race (the page replaces window.vhit after
    // document-start), so the verdict is patched NATIVELY here, with the
    // shape AdGuard verified: a window.vhit accessor that patches the
    // detectAdblock answer on every assignment, plus a bounded re-patch.
    // The same payload clears the family's own report shape
    // (failed_hosts / blocked) so the server never hears an ad-block
    // verdict. It NEVER touches the captcha, the form or the countdown —
    // the page's own state machine still runs, which is the whole point.
    /** the UpFiles file-host family (the page hosts this fix rides). */
    private static final String[] UPFILES_FAMILY = {
            "upfilesgo.com", "upfiles.com", "upfiles.app", "falpus.com", "fooak.com" };

    /** true when the base domain rides the UpFiles family. */
    public static boolean upfilesFamily(String base) {
        if (base == null || base.isEmpty()) return false;
        for (String f : UPFILES_FAMILY) if (f.equals(base)) return true;
        return false;
    }

    /** v1.4.37-beta90 (P5) — THE ARM-SCOPE GATE (the owner's order: "scope
     *  the UpFiles captcha/wall scriptlet arm to upfilesgo.com ONLY (stop
     *  re-arming on every preset swap for other hosts)"): the wall patch,
     *  the captcha takeover and the native-host scriptlet stand-down are
     *  read from the LIVE upfilesgo.com pages (the AdGuard report + the
     *  Turnstile ladder) — they arm on THAT host only. The rest of the
     *  family keeps the popup door + the net-block witness (they are not
     *  the scriptlet arm), and the sweep's re-arm on a preset swap no
     *  longer re-registers the payloads for upfiles.com / upfiles.app /
     *  falpus.com / fooak.com. */
    public static boolean upfilesFixHost(String base) {
        return "upfilesgo.com".equals(base);
    }

    /** the wall patch (its own IIFE + its own __boltUp guard so a
     *  re-registration never skips the first run on a cold document). */
    public static String upfilesWallJs() {
        return "(function(){try{\n"
                + "if(window.__boltUp)return;window.__boltUp=1;\n"
                + "var lg=function(l){try{window.Bolt&&Bolt.sjSpoof&&Bolt.sjSpoof(l);}catch(e){}};\n"
                + "function patch(o){\n"
                + "  try{if(o&&typeof o.detectAdblock==='function'){\n"
                + "    o.detectAdblock=function(){try{return Promise.resolve(false);}catch(e){return false;}};\n"
                + "  }}catch(e){}\n"
                + "  return o;}\n"
                + "try{\n"
                + "  var v=patch(window.vhit);\n"
                + "  Object.defineProperty(window,'vhit',{\n"
                + "    configurable:true,enumerable:true,\n"
                + "    get:function(){return v;},\n"
                + "    set:function(o){v=patch(o);lg('vhit');}});\n"
                + "}catch(e){}\n"
                + "try{\n"
                + "  var oj=JSON.stringify;\n"
                + "  if(oj&&!oj.__boltUp){var ns=function(v2){try{\n"
                + "    if(v2&&typeof v2==='object'\n"
                + "       &&Object.prototype.hasOwnProperty.call(v2,'failed_hosts')\n"
                + "       &&Object.prototype.hasOwnProperty.call(v2,'blocked')){\n"
                + "      v2.failed_hosts='';v2.blocked=false;}\n"
                + "  }catch(e){}return oj.apply(JSON,arguments);};\n"
                + "  ns.__boltUp=1;JSON.stringify=ns;}\n"
                + "}catch(e){}\n"
                // v1.4.37-beta82 — THE LADDER'S OWN EVIDENCE (the field:
                // "the click here to continue does nothing" with no line
                // naming WHY). Three bounded probes ride the same IIFE:
                // (a) every window.open call and whether a window came
                // back (a null answer is the site's own "popup blocked"
                // verdict); (b) every click that lands on a link, button
                // or role=button, with the ladder state it saw; (c) every
                // change of [data-ladder-state]. At most 16 diag lines and
                // 12 click lines per document, so the capture stays small.
                + "var LO=0,LC=0,LL='';\n"
                + "function diag(l){try{if(LO>=16)return;LO++;lg(l);}catch(e){}}\n"
                + "function clk(l){try{if(LC>=12)return;LC++;lg(l);}catch(e){}}\n"
                + "try{\n"
                + "  if(!window.__boltOpen){\n"
                + "    var oo=window.open;window.__boltOpen=1;\n"
                + "    window.open=function(u){\n"
                + "      var w=null;try{w=oo.apply(window,arguments);}catch(e){}\n"
                + "      try{var h='';try{h=new URL(String(u||''),location.href).hostname;}\n"
                + "        catch(e){}\n"
                + "        diag('open w='+(w?1:0)+' host='+h);}catch(e){}\n"
                + "      return w;\n"
                + "    };\n"
                + "  }\n"
                + "}catch(e){}\n"
                + "try{\n"
                + "  document.addEventListener('click',function(e){\n"
                + "    try{\n"
                + "      var t=e.target;\n"
                + "      while(t&&t.nodeType===1&&t!==document.body){\n"
                + "        var tg=String(t.tagName||'');\n"
                + "        if(tg==='A'||tg==='BUTTON'||t.getAttribute\n"
                + "           &&t.getAttribute('role')==='button')break;\n"
                + "        t=t.parentNode;\n"
                + "      }\n"
                + "      if(!t||t===document.body)return;\n"
                + "      var tx=String(t.innerText||t.textContent||'')\n"
                + "          .replace(/\\s+/g,' ').slice(0,24);\n"
                + "      var st='';\n"
                + "      try{var r=document.querySelector('[data-ladder-state]');\n"
                + "        if(r)st=String(r.getAttribute('data-ladder-state')||'');}catch(e){}\n"
                + "      clk('click t='+tx+' st='+st);\n"
                + "    }catch(e){}\n"
                + "  },true);\n"
                + "}catch(e){}\n"
                + "function lad(){\n"
                + "  try{\n"
                + "    var r=document.querySelector('[data-ladder-state]');\n"
                + "    var s=r?String(r.getAttribute('data-ladder-state')||''):'';\n"
                + "    if(s!==LL){LL=s;diag('ladder='+(s||'?'));}\n"
                + "  }catch(e){}\n"
                + "}\n"
                + "var n=0;var iv=setInterval(function(){try{\n"
                + "  if(window.vhit)patch(window.vhit);\n"
                + "  lad();\n"
                + "  if(++n>=40)clearInterval(iv);\n"
                + "}catch(e){}},1000);\n"
                + "}catch(e){}})();";
    }

    // ------------------------------------------------------------ v1.4.37-beta87
    // THE CAPTCHA TRUTH (the field: "the captcha still does not load even
    // with the ad block off", and the Continue control below it dead).
    //
    // THE MECHANISM (read from the live upfilesgo.com download pages,
    // 2026-12-26): the captcha step is Cloudflare Turnstile
    // (`challenges.cloudflare.com/turnstile/v0/api.js?render=explicit`).
    // The step's submit control is held by THREE holds —
    // `data-busy-by="ladder centratag captcha"` — and the captcha hold
    // releases only when the widget's [data-captcha] reads "solved".
    // While it reads "loading" or "unavailable" the button stays
    // DISABLED, yet its label already reads "Click here to continue", so
    // the tap looks live and does nothing. That is the whole corpse; no
    // adblock rule is involved.
    //
    // This payload is NOT an adblock fix: the UpFiles family gets it in
    // BOTH shield states. It names the widget state, the Turnstile global
    // and the challenge iframe, logs any Cloudflare error, and — when the
    // site's own loader gives up ("unavailable", its own 10 s timeout) —
    // loads the Turnstile script once itself (same nonce, same URL) and
    // renders the widget. Nothing here touches an ad or a filter.
    public static String upfilesCaptchaJs() {
        return "(function(){try{\n"
                + "if(window.__boltCap)return;window.__boltCap=1;\n"
                + "var lg=function(l){try{window.Bolt&&Bolt.sjSpoof&&Bolt.sjSpoof(l);}catch(e){}};\n"
                + "var CB=0,cs='',cr=0,cr2=0;\n"
                + "function cap(l){try{if(CB>=18)return;CB++;lg(l);}catch(e){}}\n"
                + "function el(){try{return document.querySelector('[data-captcha]');}catch(e){return null;}}\n"
                + "function st(){try{var e=el();return e?String(e.getAttribute('data-captcha')||''):'';}catch(e){return '';}}\n"
                + "function scr(){try{return document.querySelectorAll('script[src*=\"challenges.cloudflare.com\"]').length;}catch(e){return -1;}}\n"
                + "function liv(){var s=st();return s==='solved'||s==='interactive'||s==='unsolved';}\n"
                + "function census(t){try{\n"
                + "  var e=el();if(!e)return;\n"
                + "  var b=document.getElementById('link-button')||document.getElementById('link-button-free');\n"
                + "  var ifr=0;\n"
                + "  try{ifr=document.querySelectorAll('iframe[src*=\"challenges.cloudflare.com\"]').length;}catch(x){}\n"
                + "  cap('captcha t='+t+' st='+(st()||'-')+' tb='+(window.turnstile?1:0)+' scr='+scr()\n"
                + "      +' ifr='+ifr+' btn='+(b?(b.disabled?1:0):'-')+' by='+(b?String(b.getAttribute('data-busy-by')||'-'):'-'));\n"
                + "}catch(e){}}\n"
                + "function cut(b,f){try{\n"
                + "  var v=String(b.getAttribute(f)||'');\n"
                + "  var w=v.split(/\\s+/).filter(function(k){return k&&k!=='captcha';}).join(' ');\n"
                + "  if(w!==v){if(w)b.setAttribute(f,w);else b.removeAttribute(f);}\n"
                + "}catch(e){}}\n"
                + "function rel(){try{\n"
                + "  var e=el();\n"
                + "  if(e&&st()!=='solved')e.setAttribute('data-captcha','solved');\n"
                + "  var a=document.querySelectorAll('button[data-busy-by],button[data-wait-for]');\n"
                + "  for(var i=0;i<a.length;i++){var b=a[i];\n"
                + "    cut(b,'data-busy-by');cut(b,'data-wait-for');\n"
                + "    if(!b.getAttribute('data-busy-by')&&!b.getAttribute('data-wait-for'))b.disabled=false;}\n"
                + "}catch(e){}}\n"
                + "function render(e){try{\n"
                + "  if(!e||!window.turnstile||typeof window.turnstile.render!=='function')return false;\n"
                + "  var sk=e.getAttribute('data-sitekey')||'0x4AAAAAACOs2qXUfX8e7LFB';\n"
                + "  window.turnstile.render(e,{sitekey:sk,theme:e.getAttribute('data-theme')||'auto',\n"
                + "    language:e.getAttribute('data-language')||'en',\n"
                + "    callback:function(){cap('captcha own=solved');rel();\n"
                + "      var n=0,iv2=setInterval(function(){rel();if(++n>=25)clearInterval(iv2);},400);},\n"
                + "    'error-callback':function(c){cap('captcha own=err '+(c||''));}});\n"
                + "  cap('captcha own=render');\n"
                + "  return true;\n"
                + "}catch(x){cap('captcha own=throw');return false;}}\n"
                + "function add(t){try{\n"
                + "  if(window.__boltTsAdd)return;\n"
                + "  window.__boltTsAdd=1;\n"
                + "  var s=document.createElement('script');\n"
                + "  try{var m=document.querySelector('meta[property=\"csp-nonce\"]');\n"
                + "    var n=m?(m.getAttribute('content')||m.getAttribute('nonce')):'';\n"
                + "    if(n)s.nonce=n;}catch(x){}\n"
                + "  s.async=true;\n"
                + "  s.onload=function(){try{\n"
                + "    if(window.turnstile){render(el());}else{cap('captcha own=late');}\n"
                + "  }catch(x){}};\n"
                + "  s.onerror=function(){cap('captcha own=load-fail');};\n"
                + "  s.src='https://challenges.cloudflare.com/turnstile/v0/api.js?render=explicit';\n"
                + "  (document.head||document.documentElement).appendChild(s);\n"
                + "  cap('captcha own=ask t='+t+' scr='+scr());\n"
                + "}catch(e){}}\n"
                + "function own(t,again){try{\n"
                + "  var e=el();if(!e)return;\n"
                + "  if(liv())return;\n"
                + "  if(window.turnstile){render(e);return;}\n"
                + "  if(!again&&scr()>0)return;\n"
                + "  if(again){if(cr2>=1)return;cr2=1;}else{if(cr>=1)return;cr=1;}\n"
                + "  add(t);\n"
                + "}catch(e){}}\n"
                + "try{window.addEventListener('error',function(ev){\n"
                + "  try{\n"
                + "    var f=String(ev&&ev.filename||'').toLowerCase();\n"
                + "    var m=String(ev&&ev.message||'');\n"
                + "    if(f.indexOf('cloudflare')<0&&f.indexOf('turnstile')<0\n"
                + "       &&m.toLowerCase().indexOf('turnstile')<0)return;\n"
                + "    var h='';try{h=f.split('/')[2]||'';}catch(x){}\n"
                + "    cap('captcha err='+m.slice(0,40)+' f='+h);\n"
                + "  }catch(e){}\n"
                + "},true);}catch(e){}\n"
                + "var n=0;\n"
                + "var iv=setInterval(function(){try{\n"
                + "  var s2=st();\n"
                + "  if(s2!==cs){cs=s2;cap('captcha st='+(s2||'-'));if(s2==='solved')rel();}\n"
                + "  n++;\n"
                + "  if(n===2||n===6)census(n);\n"
                + "  if(n===5)own(5,false);\n"
                + "  if(n===11){census(11);own(11,true);}\n"
                + "  if(n===20){census(20);clearInterval(iv);}\n"
                + "}catch(e){}},1000);\n"
                + "}catch(e){}})();";
    }

    // ------------------------------------------------------------ v1.4.37-beta81
    // THE FAST-CLICK DOOR (the field: `dl offer` 09:01:37.174, `dl prewarm`
    // 09:01:37.360 — 186 ms later — then `dl result failed status=404`).
    //
    // THE MECHANISM: the send-anywhere receive page mints a ONE-TIME download
    // URL, clicks an anchor with it, and ~100 ms later tells its server the
    // download is complete. A fetch that starts after that beat finds the URL
    // retired. The native door (onDownloadStart) is the earliest point the
    // BROWSER hears about the click, but the listener still has work in front
    // of the fetch. This hook runs INSIDE the page, before the anchor's own
    // click handler: it hands the URL to the engine at once, and the native
    // listener's own prewarm then dedupes onto the same item by URL. Only an
    // anchor that carries a download attribute on the transfer family calls
    // it — a navigation click costs one attribute test and nothing else.
    // ------------------------------------------------------------ v1.4.37-beta82
    // THE RELAY IFRAME DOOR (the beta81 field log: `dl offer send-anywhere.com
    // p29ea3886` with NO `dl fast-click`, then `HTTP 404`, `text/html`, 0 bytes,
    // plus `dl fail gate=skip reason=nofam`).
    //
    // Read from the live FloatingMenu bundle: Send Anywhere's 6-digit relay
    // transfer does NOT click <a download>. It creates a hidden <iframe> with
    // src="${server}webfile/${key}?device_key=...&timezone=..." and appends it
    // to document.body. WebView opens that GET first, fires onDownloadStart,
    // and cancels its own request — so Bolt's DownloadEngine second GET arrives
    // at an already-consumed relay stream and gets 404. Intercepting the iframe
    // src setter (and setAttribute) BEFORE WebView loads it hands the URL to
    // Bolt.dlFast and leaves the iframe blank, giving DownloadEngine the FIRST
    // and ONLY connection.
    /** the fast-click + relay-iframe hook (own IIFE + own __boltFc guard). */
    public static String transferFastClickJs() {
        return "(function(){try{\n"
                + "if(window.__boltFc)return;window.__boltFc=1;\n"
                + "var A=window.HTMLAnchorElement&&window.HTMLAnchorElement.prototype;\n"
                + "if(A&&A.click){\n"
                + "  var oc=A.click;\n"
                + "  A.click=function(){\n"
                + "    try{\n"
                + "      var h=this.href||'';\n"
                + "      if(h.indexOf('http')===0&&this.hasAttribute\n"
                + "         &&this.hasAttribute('download')){\n"
                + "        var n=this.getAttribute('download')||'';\n"
                + "        try{if(window.Bolt&&Bolt.dlFast)Bolt.dlFast(h,n);}catch(e){}\n"
                + "      }\n"
                + "    }catch(e){}\n"
                + "    return oc.apply(this,arguments);\n"
                + "  };\n"
                + "}\n"
                + "var seen=window.__boltFcR||(window.__boltFcR={});\n"
                + "function catchRelay(u){\n"
                + "  try{\n"
                + "    var s=u==null?'':String(u);\n"
                + "    if(s.indexOf('http')!==0||s.indexOf('/webfile/')===-1)return false;\n"
                + "    if(!(window.Bolt&&Bolt.dlFast))return false;\n"
                + "    if(!seen[s]){seen[s]=1;Bolt.dlFast(s,'');}\n"
                + "    return true;\n"
                + "  }catch(e){return false;}\n"
                + "}\n"
                + "var IP=window.HTMLIFrameElement&&window.HTMLIFrameElement.prototype;\n"
                + "var sd=IP&&Object.getOwnPropertyDescriptor(IP,'src');\n"
                + "if(sd&&sd.set){\n"
                + "  Object.defineProperty(IP,'src',{\n"
                + "    configurable:true,enumerable:sd.enumerable,\n"
                + "    get:sd.get,\n"
                + "    set:function(v){if(catchRelay(v))return;return sd.set.call(this,v);}\n"
                + "  });\n"
                + "}\n"
                + "var EP=window.Element&&window.Element.prototype;\n"
                + "if(EP&&EP.setAttribute){\n"
                + "  var oa=EP.setAttribute;\n"
                + "  EP.setAttribute=function(k,v){\n"
                + "    try{\n"
                + "      if(this&&this.tagName==='IFRAME'&&k&&String(k).toLowerCase()==='src'\n"
                + "         &&catchRelay(v))return;\n"
                + "    }catch(e){}\n"
                + "    return oa.apply(this,arguments);\n"
                + "  };\n"
                + "}\n"
                + "}catch(e){}})();";
    }

    /** true when the base domain rides the TransferAd family. */
    public static boolean transferAdFamily(String base) {
        if (base == null || base.isEmpty()) return false;
        for (String f : TRANSFER_AD_FAMILY) if (f.equals(base)) return true;
        return false;
    }

    /** v1.4.37-beta36 (P1) — the spoof payload (its own IIFE + its own
     *  __boltTa guard). Its own IIFE + its own guard so a re-registration
     *  never skips the first run on a cold-armed document. Empty string
     *  never — the family check is the caller's. */
    public static String transferAdDefuserJs() {
        return "(function(){try{\nif(window.__boltTa)return;window.__boltTa=1;\nvar lg=function(l){try{window.Bolt&&Bolt.sjSpo" +
                "of&&Bolt.sjSpoof(l);}catch(e){}};\nif(!window.dawin3){window.dawin3={\n  initAd:function(c){try{\n    var cb=(" +
                "c&&c.callback)||{};\n    if(cb.onAdVideoComplete){lg('initad');cb.onAdVideoComplete();}\n    else if(cb.onComp" +
                "lete){lg('initad');cb.onComplete();}\n    else if(cb.onAdError){try{cb.onAdError();}catch(x){}}\n  }catch(e){}" +
                "},\n  startAd:function(){}\n};}\ntry{\n  var HSE=window.HTMLScriptElement&&window.HTMLScriptElement.prototype;" +
                "\n  if(HSE&&HSE.addEventListener){\n    var oa=HSE.addEventListener;\n    HSE.addEventListener=function(t,f){\n" +
                "      try{\n        if(t==='load'&&typeof f==='function'&&this&&this.src\n           &&/dawin\\.tv|vplayer/i.t" +
                "est(String(this.src))){\n          lg('script');\n          try{f.call(this,{target:this,type:'load'});}catch(" +
                "x){}\n          return;\n        }\n      }catch(e){}\n      return oa.apply(this,arguments);\n    };\n  }\n}c" +
                "atch(e){}\nfunction uk(){\n  try{\n    if(uk.done)return;\n    if(document.querySelector('[class*=\"sa-icon-icon_download\"],.link-download')){\n      if(!uk.sawdl){uk.sawdl=1;lg('dlctl');}\n      return;\n    }\n    var els=document.querySelectorAll('.TransferAd,[class*=\"TransferAd\"]'" +
                ");\n    var any=els.length>0;\n    for(var i=0;i<els.length;i++){\n      var e=els[i],done=false;\n      for(v" +
                "ar k in e){\n        if(k.indexOf('__react')!==0)continue;\n        var f=e[k];\n        if(!f||!f.return)cont" +
                "inue;\n        for(var h=0;h<16&&f;h++){\n          if(f.stateNode&&typeof f.stateNode.onComplete==='function'" +
                "){\n            try{lg('fiber');uk.done=1;f.stateNode.onComplete();}catch(x){}\n            done=true;break;\n          " +
                "}\n          f=f.return;\n        }\n        if(done)break;\n      }\n    }\n    if(!uk.said&&any){uk.said=1;l" +
                "g('gate=open');}\n  }catch(e){}\n}\nvar n=0;\ntry{\n  var biv=window.setInterval(function(){\n    try{uk();}ca" +
                "tch(x){}\n    if(++n>=24){try{window.clearInterval(biv);}catch(x){}}\n  },2500);\n}catch(e){}\n}catch(e){}})()" +
                ";";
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
    /** v1.4.37-beta91 — THE EARLY WALL PATCH. A document-start script only
     *  reaches documents loaded AFTER it is registered, so a patch armed at
     *  load time could lose the race with the site's detector. This one is
     *  registered once per WebView, before anything loads. */
    private static final WeakHashMap<WebView, androidx.webkit.ScriptHandler>
            WALL = new WeakHashMap<>();

    public static void armWallBootstrap(WebView w) {
        if (w == null || !featureSupported()) return;
        try {
            synchronized (WALL) {
                if (WALL.containsKey(w)) return;
                Set<String> rules = new HashSet<>();
                for (String f : UPFILES_FAMILY) {
                    rules.add("https://" + f);
                    rules.add("https://*." + f);
                }
                WALL.put(w, androidx.webkit.WebViewCompat
                        .addDocumentStartJavaScript(w, upfilesWallJs(), rules));
            }
        } catch (Throwable ignored) {}
    }

    /** shield off for a family site: drop the early patch again. */
    public static void disarmWallBootstrap(WebView w) {
        try {
            androidx.webkit.ScriptHandler h;
            synchronized (WALL) { h = WALL.remove(w); }
            if (h != null) h.remove();
        } catch (Throwable ignored) {}
    }

    /** v1.4.37-beta90 — drop a site's registration when its payload became
     *  empty (arm() ignores empty payloads and would leave the old one). */
    public static void disarm(WebView w, String sig) {
        androidx.webkit.ScriptHandler h = null;
        synchronized (ARMED) {
            LinkedHashMap<String, ScriptHandle> sigs = ARMED.get(w);
            ScriptHandle prev = sigs == null || sig == null ? null : sigs.remove(sig);
            if (prev != null) h = prev.handle;
        }
        if (h != null) try { h.remove(); } catch (Throwable ignored) {}
    }

    public static boolean arm(WebView w, String host, String base,
            String payload) {
        if (w == null || payload == null || payload.isEmpty()) return false;
        if (!featureSupported()) return false;
        if (host == null || host.isEmpty()) return false;
        String sig = base == null ? host : base;
        androidx.webkit.ScriptHandler toRemove = null;
        synchronized (ARMED) {
            LinkedHashMap<String, ScriptHandle> sigs = ARMED.get(w);
            if (sigs == null) {
                sigs = new LinkedHashMap<String, ScriptHandle>(16, 0.75f, true);
                ARMED.put(w, sigs);
            }
            ScriptHandle prev = sigs.get(sig);
            if (prev != null && prev.len == payload.length()
                    && prev.hash == payload.hashCode()) return false;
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
            ScriptHandle evicted = null;
            synchronized (ARMED) {
                LinkedHashMap<String, ScriptHandle> sigs = ARMED.get(w);
                if (sigs != null) {
                    if (!sigs.containsKey(sig) && sigs.size() >= ARM_CAP) {
                        java.util.Iterator<java.util.Map.Entry<String, ScriptHandle>> it =
                                sigs.entrySet().iterator();
                        if (it.hasNext()) {
                            evicted = it.next().getValue();
                            it.remove();
                        }
                    }
                    sigs.put(sig, new ScriptHandle(h, payload));
                }
            }
            if (evicted != null) {
                try { evicted.handle.remove(); } catch (Throwable ignored) {}
            }
            return true;
        } catch (Throwable ignored) {
            return false;
        }
    }
}
