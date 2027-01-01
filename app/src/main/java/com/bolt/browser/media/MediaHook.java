package com.bolt.browser.media;

import com.bolt.browser.util.Prefs;

/** Builds the JavaScript injected into every page: media detection, vocal EQ,
 *  volume boost, speed, background play, cookie blocker, element inspector.
 *
 *  v1.3.13 media core rebuild ("works on every site, not just YouTube"):
 *  - tracks EVERY <video>/<audio> element via capture-phase media events
 *    (no polling scan for detection; the scan loop stays for the booster EQ);
 *  - reports state changes immediately + 1s position beats to the service;
 *  - spoof layer: document.hidden/visibilityState + hasFocus() + page-level
 *    blur/visibilitychange/pagehide are swallowed ONLY while the page is
 *    REALLY backgrounded, so players never learn the app went away and never
 *    pause. Element-level blur (form fields) is never touched. rAF is
 *    diverted to timers while hidden so rAF-driven players keep buffering.
 *    The old auto-resume watchdog / echo-reversal war is GONE — the page
 *    never pauses in the first place, so nothing needs reversing.
 *  - commands: __boltCmd('toggle'|'play'|'pause'|'stop'|'seek'|'seekTo'|
 *    'speed'|'vol'|'vocal', arg).
 *  This JS is mirrored by scripts/test_media_hook.js (mock-DOM tests). */
public class MediaHook {

    // ---- v1.4.31 — THE SINGLE-INJECTION LAW (the duplicate-injection
    // corpse: core() was evaluated at onPageStarted AND onPageCommitVisible
    // — two full script parses per document, plus the FrameHooks/ShadowGate
    // twins, all on every navigation). The core is registered as a
    // DOCUMENT-START script once per WebView (the same mechanism the other
    // three hooks use — which also widens main-frame-only coverage to
    // EVERY frame); the evaluateJavascript twin becomes a no-op when the
    // registration succeeded, and WebViews without the feature keep ONE
    // guarded fallback per document (at onPageStarted only).

    /** the one-attempt map: a registration is attempted once per WebView. */
    private static final java.util.WeakHashMap<android.webkit.WebView, Boolean> TRIED =
            new java.util.WeakHashMap<>();
    /** the succeeded map: the twins no-op only when a registration LANDED. */
    private static final java.util.WeakHashMap<android.webkit.WebView, Boolean> ARMED =
            new java.util.WeakHashMap<>();

    /** v1.4.31 — process-wide fallback-eval counter for the perf nav line
     *  (what the client adds up per document: how many fallback evaluates
     *  actually fired, and how many bytes they carried). */
    public static volatile int evalCount = 0;
    public static volatile long evalBytes = 0;

    /** v1.4.31 — PURE (gate-compiled): the single-injection decision —
     *  evaluate the fallback ONLY when this WebView has no successful
     *  document-start registration. */
    static boolean needsFallbackEval(boolean docStartArmed) {
        return !docStartArmed;
    }

    /** v1.4.31 — register the core script at document start, ONCE per
     *  WebView, before its first loadUrl (called from Tab.buildWeb beside
     *  FrameHooks/ShadowGate/PasskeyCompat). Never throws. */
    public static void arm(android.webkit.WebView w, Prefs p) {
        if (w == null) return;
        synchronized (TRIED) {
            if (TRIED.containsKey(w)) return;
            TRIED.put(w, Boolean.TRUE);
        }
        try {
            if (androidx.webkit.WebViewFeature.isFeatureSupported(
                    androidx.webkit.WebViewFeature.DOCUMENT_START_SCRIPT)) {
                androidx.webkit.WebViewCompat.addDocumentStartJavaScript(
                        w, core(p), java.util.Collections.singleton("*"));
                synchronized (ARMED) { ARMED.put(w, Boolean.TRUE); }
            }
        } catch (Throwable ignored) {
            // old WebView / registration race: the onPageStarted fallback
            // keeps one guarded evaluateJavascript per document
        }
    }

    /** v1.4.31 — the ONE evaluateJavascript fallback per document for
     *  WebViews without DOCUMENT_START_SCRIPT support (the commit-time
     *  twin is gone; the script's own __boltCoreArmed guard keeps re-runs
     *  harmless). No-op when the registration succeeded.
     *  v1.4.33 — THE FALLBACK DIAG (the repeated-injection corpse: inj=17
     *  bytes=250441 on m.youtube.com — something re-evaluated per SPA
     *  event and nothing said WHICH hook or WHY). Every fallback that
     *  actually fires now names itself: `hook fallback name=core
     *  armed=<bool> feature=<bool>` — armed = the document-start
     *  registration landed on this WebView, feature = the WebView
     *  supports DOCUMENT_START_SCRIPT at all. No URL, no host, nothing
     *  page-derived rides the line (the no-secret-diag law). */
    public static void injectCore(android.webkit.WebView w, Prefs p) {
        if (w == null) return;
        boolean armed;
        synchronized (ARMED) { armed = ARMED.containsKey(w); }
        if (!needsFallbackEval(armed)) return;
        String js = core(p);
        evalCount++;
        evalBytes += js.length();
        try {
            com.bolt.browser.util.Diag.log(w.getContext(),
                    "hook fallback name=core armed=" + armed + " feature="
                            + featureSupported());
        } catch (Throwable ignored) {}
        try { w.evaluateJavascript(js, null); } catch (Throwable ignored) {}
    }

    /** v1.4.33 — the DOCUMENT_START_SCRIPT capability (the fallback
     *  diag's feature= input; also the arm() gate). PUBLIC: the FrameHooks/
     *  ShadowGate fallback diags read it from the util package. */
    public static boolean featureSupported() {
        try {
            return androidx.webkit.WebViewFeature.isFeatureSupported(
                    androidx.webkit.WebViewFeature.DOCUMENT_START_SCRIPT);
        } catch (Throwable t) {
            return false;
        }
    }

    /** v1.4.37-beta73 (T1a) — THE CLICK-COUNTER ARM: the page-side
     *  witness the touch-drop diagnostic reads (the brain's brief asked
     *  for it "via the media hook" — this IS the media hook's every-
     *  document payload). Three capture-phase document listeners, two
     *  counters: __boltClickN counts DOM 'click' events (with
     *  __boltClickAt = the page-clock ms each fired) and __boltPon
     *  counts pointerup/touchend (the synth path's own input-arrival
     *  witness). THE SPLIT is the hands' refinement over the brief's
     *  unified counter, named with evidence: a unified click+pointerup+
     *  touchend number would read a tap whose input ARRIVED but whose
     *  click never synthesized (the tap-detection-hold class — a prime
     *  suspect) as "registered" via the touchend increment — the exact
     *  false negative that would defeat the diagnostic's purpose. The
     *  split discriminates: no click + no input = the true dispatch
     *  drop; no click + input arrived = the synth/tap-hold class; click
     *  = registered. Bounded: three listeners, three numbers, no
     *  teardown (they die with the document); composed into core()
     *  behind the __boltCoreArmed guard (once per document, main
     *  frame only).
     *  v1.4.37-beta77 (T2) — __boltPonAt rides the pointer counter: the
     *  page-clock ms of the LAST pointerup/touchend (the renderer's
     *  first-synthesized-pointer witness the 'touch synth' line's
     *  downToPointer= reads — the timing that names the renderer-synth
     *  class against the SPA-preventDefault one). */
    public static String clickCounterJs() {
        return "try{"
                + "window.__boltClickN=0;window.__boltClickAt=0;"
                + "window.__boltPon=0;window.__boltPonAt=0;"
                + "document.addEventListener('click',function(){"
                + "try{window.__boltClickN++;window.__boltClickAt=Date.now();}"
                + "catch(x){}},true);"
                + "document.addEventListener('pointerup',function(){"
                + "try{window.__boltPon++;window.__boltPonAt=Date.now();}"
                + "catch(x){}},true);"
                + "document.addEventListener('touchend',function(){"
                + "try{window.__boltPon++;window.__boltPonAt=Date.now();}"
                + "catch(x){}},true);"
                + "}catch(e){}";
    }

    /** Core script injected at onPageStarted (v1.4.31: one fallback per
     *  document on non-document-start WebViews) or registered at document
     *  start. */
    public static String core(Prefs p) {
        String settings = mediaSettingsJson(p);
        return "(function(){\n"
                // v1.4.32 — MAIN-FRAME-ONLY (the v1.4.31 "*" registration
                // widened coverage BY ACCIDENT: document-start rides every
                // frame, and an ad iframe must never own the notification,
                // the wake-lock or the media-session beats). The core
                // early-returns in any non-top frame — the v1.4.30-and-
                // earlier posture (onPageStarted was main-frame only)
                // restored inside the registered script itself.
                + "if(window!==window.top)return;\n"
                // v1.4.33 — the once-per-document guard grew the LAW name:
                // __boltCoreArmed is the flag the repeated-injection probe
                // pins (any stray evaluateJavascript of this script is a
                // cheap no-op inside the page); __boltCore rides for the
                // standing references.
                + "if(window.__boltCoreArmed||window.__boltCore)return;"
                + "window.__boltCoreArmed=1;window.__boltCore=1;\n"
                // v1.4.37-beta73 (T1a) — THE CLICK-COUNTER ARM rides the
                // every-document core payload (behind the armed guard —
                // once per document, main frame only): the touch-drop
                // diagnostic's page-side witness.
                + clickCounterJs() + "\n"
                + "var SET=" + settings + ";\n"
                // v1.4.37-beta97 — THE FIRST-FRAME COSMETIC DOOR (the field:
                // "the ad loads before the blocker can load"): cosmetic CSS
                // used to arrive only through the per-family document-start
                // registration armed at load doors, so a first visit, a
                // redirect or a cold engine showed ad boxes until a later
                // door ran. The media core IS a document-start script on
                // every WebView (origin "*", registered at buildWeb before
                // the first load): it asks the native bridge for this page's
                // sheet and injects it before any page script runs. Same
                // style id the family payload replaces later, and the armed
                // marker is NOT set, so the scriptlet/procedural half still
                // runs when its payload lands. Empty answer (cold engine,
                // no bridge) falls back to the old doors untouched.
                // v1.4.37-beta98 — THE BRIDGE-READY RETRY: the document-start
                // core can run a beat before window.Bolt is bound, and the
                // first pageCss answer can arrive while the document root
                // is still missing. Retry the bridge briefly and retry the
                // injection on DOM mutations / a short interval so the
                // first-frame sheet actually lands.
                + "try{if(typeof location!=='undefined'&&location.href"
                + "&&(location.protocol==='http:'||location.protocol==='https:')){"
                + "var __bt=0,__bdone=0;"
                + "var __btry=function(){try{"
                + "if(__bdone||window.__boltCssEarly||window.__boltCosmeticArmed)return;"
                + "var B=window.Bolt;"
                + "if(!B||!B.pageCss){if(__bt++<20)setTimeout(__btry,15);return;}"
                + "var bc=B.pageCss(location.href);"
                + "if(!bc||typeof bc!=='string'){__bdone=1;return;}"
                + "window.__boltCssEarly=1;__bdone=1;"
                + "var ap=function(){try{"
                + "var s=document.getElementById('bolt-adcss');"
                + "if(!s){var h=document.head||document.documentElement;if(!h)return false;"
                + "s=document.createElement('style');s.id='bolt-adcss';h.appendChild(s);}"
                + "s.textContent=bc;return true;}catch(e){return false;}};"
                + "if(!ap()){try{var mo=new MutationObserver(function(){"
                + "if(ap()){try{mo.disconnect();}catch(e){}}});"
                + "mo.observe(document,{childList:true,subtree:true});"
                + "setTimeout(function(){try{mo.disconnect();}catch(e){}},4000);}catch(e){}"
                + "var tr=0,tt=setInterval(function(){try{"
                + "if(ap()||++tr>40){clearInterval(tt);}}catch(e){}},50);"
                + "}}catch(e){}};"
                + "__btry();}}catch(e){}\n"
                + "var chains=new WeakMap();\n"
                // foreign audio-claim tracking: patch createMediaElementSource BEFORE
                // any page/script code runs so we can see when SOMEONE ELSE attaches
                // an audio graph to a media element. Bolt's own booster must never
                // steal that route — a stolen route is exactly why a userscript's
                // volume panel silently stops applying changes until a reload.
                + "var foreign=new WeakSet();var boltBusy=false;\n"
                + "try{var __AC=window.AudioContext||window.webkitAudioContext;"
                + "if(__AC&&__AC.prototype&&__AC.prototype.createMediaElementSource&&!__AC.prototype.__boltGuard){"
                + "__AC.prototype.__boltGuard=1;"
                + "var __origCmes=__AC.prototype.createMediaElementSource;"
                + "__AC.prototype.createMediaElementSource=function(el){"
                + "try{if(el&&!boltBusy)foreign.add(el);}catch(x){}"
                + "return __origCmes.apply(this,arguments);};}}catch(e){}\n"
                // ================= v1.3.67 THE PiP SURVIVAL KIT =================
                // The v1.3.66 field log: 'fs pip pin=1 player=1' (the fast
                // path WORKED — the player was pinned) + 'fs pip fight n=1'
                // + the video still pauses instantly on m.youtube.com. The
                // reversal is stronger than the 5-try bound — exactly the
                // v1.3.66 handoff's prediction; this kit is the named next
                // lever, three layers + a decoder, ALL gated on the PiP
                // session flag (window.__boltpip, armed by PipVideo.pinJs,
                // disarmed by unpinJs) so the desktop path (which never
                // pauses inside PiP and whose custom view survives the
                // shrink) is byte-for-byte untouched.
                // ---- LAYER 3a: THE PAUSE DECODER + v1.3.68 THE PAUSE GATE ----
                // While a PiP session is armed, every page-side pause() is
                // recorded with its JS call stack (media events fire from
                // DOM tasks — the caller is already gone by the time any
                // listener runs, so the METHOD is the only interception
                // point). pipFight/pipGate report the recorded stack:
                // 'js=1 st=…' names the pausing module; js=0 with a pause
                // = NO JS caller = a renderer-side pause (a different bug
                // class).
                // v1.3.68 — THE DECODE THAT NAMED THE ENEMY: the v1.3.67
                // field log's 'fs pip fight n=1 js=0 st=Error | at
                // __HME.pause | at g.fZ.pause (player-plasma base.js)'
                // — the stack convicts YouTube's OWN mobile player JS of
                // the pause (the js=0 was a Java-side parse bug, not a
                // renderer pause), AND the user's report ("one word plays,
                // 2 second pause, one word play and repeat") is the pipFight
                // SCHEDULE itself: every try re-plays a word, the player
                // re-pauses within ~1 s, the next try lands after the
                // growing delay. A counter that plays AFTER the pause can
                // never produce continuous audio — only PREVENTING the
                // pause from executing can. So while the session is armed,
                // a NON-USER page-side pause of the ACTIVE element is
                // swallowed ENTIRELY (never reaches the element) and the
                // player's own API is nudged back to playing in the same
                // breath (ytApi playVideo — the state machine resyncs to
                // playing and keeps feeding the MSE buffer; YouTube keeps
                // buffering while it BELIEVES it is paused, so the element
                // never starves). Escapes, all load-bearing: __userPaused
                // (the user's own pause via the window's controls /
                // notification passes through untouched), ended (natural
                // end), !isConnected, this!==active (ad/element switches
                // are not ours to gate), a page gesture <2 s ago (on 12+
                // expanded-PiP surfaces the page keeps its own pause
                // button — a tap must work), and the rate limiter (12
                // swallows inside 3 s = a pathological reversal loop ->
                // 5 s of pass-through so pipFight owns it, then the gate
                // re-arms; the observed mobile cadence of one pause per
                // 0.5–3 s never trips it). The swallow reports 'pipgate'
                // events carrying the SAME decoder payload, so the pauser
                // stays NAMED even with the gate active.
                + "try{var __HME=(typeof HTMLMediaElement!=='undefined')?HTMLMediaElement:(window.HTMLMediaElement);\n"
                + "if(__HME&&__HME.prototype&&typeof __HME.prototype.pause==='function'&&!__HME.prototype.__boltPPG){\n"
                + "__HME.prototype.__boltPPG=1;var __origPause=__HME.prototype.pause;\n"
                + "__HME.prototype.pause=function(){try{if(window.__boltpip){\n"
                + "this.__boltPPS=String((new Error()).stack||'');\n"
                + "if(this===active&&!this.__userPaused&&!this.ended&&this.isConnected"
                + "&&Date.now()-lastGesture>=2000&&!pipGateTripped()){"
                + "pipGateN++;"
                + "if(pipGateN<=3||pipGateN%20===0){try{Bolt.mediaEvent('pipgate',pipEvt(this,pipGateN));}catch(x){}}"
                + "try{ytApi(this,true);}catch(x){}"
                + "return;}}}catch(x){}\n"
                + "return __origPause.apply(this,arguments);};}}catch(e){}\n"
                // ---- v1.3.69 LAYER 0: THE OUTER-SIZE SPOOF (the premise kill) ----
                // The v1.3.68 field log: 'fs pip gate n=1 js=1' AND 'fs pip
                // fight n=2 js=1' with the SAME stack — the handoff's own
                // "rate limiter degraded to the fight" evidence combo — and
                // the user's report a STEADY "2 s plays, 2 s pause" loop,
                // with keepalive pos FROZEN (30/360 s for minutes: the
                // element stopped accumulating time — the stream starved
                // behind a player that believes it is paused). The enemy's
                // OWN CODE (player build a5c2aafe, fetched and read at the
                // stack's own line numbers) convicts a POLL, not a reaction:
                // bY (base.js:5850) is the player's onVideoProgress TICK
                // handler — every progress tick it re-evaluates
                //   O.jn ("html5_picture_in_picture_blocking_ontimeupdate")
                //   && visibility.Zj() (== pictureInPicture)
                //   && O.yb ("uniplayer_block_pip")
                //   && !videoData.backgroundable -> this.pauseVideo()
                // and pictureInPicture is latched by gY (base.js:5890), the
                // window RESIZE handler (registered at base.js:4068):
                //   b = window.outerHeight*window.outerWidth (tiny in PiP)
                //   a = window.screen.width*window.screen.height
                //   b/a < .33 -> "we are in a browser PiP window"
                //   -> visibility.Hu(true)  (+ a direct mediaElement pause
                //      in the non-Tn branch)
                // Android's activity-PiP shrink is INDISTINGUISHABLE from
                // browser document-PiP to that check — the entire v1.3.66-68
                // war (gate swallow -> ytApi resync -> next tick pause ->
                // 12-in-3 s limiter -> 5 s pass-through -> the stutter) was
                // one FALSE PREMISE. THE FIX kills the premise at the source:
                // while the session is armed, window.outerWidth/outerHeight
                // report screen.width/height (ratio 1 — "same window as
                // ever"; the same class of lie as document.hidden=false in
                // background play, and the exact state the page enjoyed
                // before PiP). Only two other outer readers exist in the
                // whole player build (a telemetry collector base.js:990 and
                // a chromeless-template sizer base.js:5796) — both inert
                // here. Installed ONCE per page at boot; the getter
                // delegates to the ORIGINAL accessor while disarmed, so the
                // expand-back sees live sizes again and enter/exit/enter
                // cycles reuse the same install. PipVideo.pinJs then hands
                // the player ONE resync resize (marked __boltRS — pipMuted
                // lets exactly that event through) so gY re-evaluates with
                // the spoofed size and UN-latches the premise; without the
                // resync the already-latched pictureInPicture would persist
                // until the next real resize, which the mutes swallow.
                + "var __boltOuterArm=0;\n"
                + "function pipOuterSpoof(){try{\n"
                + "if(window.__boltOuterArm)return;window.__boltOuterArm=1;\n"
                + "var sw=0,sh=0;"
                + "try{if(window.screen){sw=window.screen.width*1||0;sh=window.screen.height*1||0;}}catch(x){}"
                + "if(!sw||!sh)return;"
                + "var defs=[['outerWidth',sw],['outerHeight',sh]];"
                + "for(var i=0;i<defs.length;i++){(function(name,val){try{"
                + "var orig=null;"
                + "try{var d=Object.getOwnPropertyDescriptor(window,name);if(d&&d.get)orig=d.get;}catch(x){}"
                + "if(!orig){try{if(typeof Window!=='undefined'&&Window.prototype){"
                + "var dp=Object.getOwnPropertyDescriptor(Window.prototype,name);"
                + "if(dp&&dp.get)orig=dp.get;}}catch(x){}}"
                + "var fb=0;try{fb=window[name]*1||val;}catch(x){fb=val;}"
                + "Object.defineProperty(window,name,{configurable:true,"
                + "get:function(){try{if(window.__boltpip)return val;}catch(x){}"
                + "if(orig){try{return orig.call(window);}catch(x){}}"
                + "return fb;}});}catch(x){}})(defs[i][0],defs[i][1]);}\n"
                + "}catch(x){}}\n"
                // ---- LAYER 1: THE EXIT GATE ----
                // The mobile player exits element fullscreen ~260 ms into
                // PiP (the v1.3.62 measurement — a debounced resize
                // reaction at the shrunk viewport; the desktop player
                // ignores the shrink, which is the whole mobile/desktop
                // behavioral split). That exit tears the custom view down
                // and pivots the player's state machine — the pivot that
                // pauses and keeps reversing plays. While the session is
                // armed, the page's exitFullscreen calls are swallowed and
                // counted: the custom view STAYS UP and the mobile PiP
                // session takes the desktop configuration.
                // v1.3.68 — THE WINDOW WAS SIZED FOR ONE REACTION. The
                // v1.3.67 field log: exitgate n=1 (the first exit, ~270 ms
                // in, swallowed) but 'fs hide inpip' still landed at +5.7 s
                // and +15.2 s in the two attempts — the player RE-EVALUATES
                // and RETRIES exitFullscreen long after the old 2.5 s entry
                // window expired. The gate now covers the WHOLE armed
                // session; the time window is replaced by a GESTURE escape:
                // a REAL page touch/click/keydown after arming sets
                // window.__boltPipG (onGesture) and re-opens the gate — on
                // Android 10 PiP the page is never touched (nothing
                // changes there), while any interactive surface (12+
                // expanded PiP) keeps its own exit button. pipJs resets the
                // flag once per session at the arming stamp; unpinJs
                // clears it with the disarm.
                + "function __boltPipEntry(){try{"
                + "if(!window.__boltpip)return false;"
                + "if(window.__boltPipG)return false;"
                + "return true;}catch(x){return false;}}\n"
                + "function __boltGateExit(){try{"
                + "if(__boltPipEntry()){try{window.__boltPipExits=(window.__boltPipExits||0)+1;"
                + "Bolt.mediaEvent('pipexit','{\"n\":'+window.__boltPipExits+'}');}catch(x){}"
                + "return true;}}catch(x){}return false;}\n"
                + "function __boltWrapExit(obj,name){try{var orig=obj[name];"
                + "if(typeof orig!=='function'||obj.__boltPXG)return;"
                + "obj.__boltPXG=1;obj[name]=function(){try{"
                // the swallow must still answer a THENABLE — the real API
                // returns a Promise and pages chain .catch() on it (a bare
                // undefined would throw inside the player's own handler)
                + "if(__boltGateExit())return Promise.resolve();}catch(x){}"
                + "return orig.apply(this,arguments);};}catch(x){}}\n"
                + "try{var __bxOk=false;"
                + "if(typeof Document!=='undefined'&&Document.prototype){"
                + "__boltWrapExit(Document.prototype,'exitFullscreen');"
                + "__boltWrapExit(Document.prototype,'webkitExitFullscreen');"
                + "__bxOk=!!Document.prototype.__boltPXG;}"
                + "if(!__bxOk){__boltWrapExit(document,'exitFullscreen');"
                + "__boltWrapExit(document,'webkitExitFullscreen');}}catch(e){}\n"
                + "var gesture=false;\n"
                // ---- audio chain (vocal boost + volume) ----
                // SET.booster=false disables the in-page booster entirely (no
                // AudioContext, no playbackRate enforcement) so userscripts that
                // attach their own audio graph never collide with ours.
                + "function sameOrigin(v){try{var s=v.currentSrc||v.src;if(!s)return false;"
                + "if(s.indexOf('blob:')===0||s.indexOf('data:')===0)return true;"
                + "return new URL(s,location.href).origin===location.origin;}catch(e){return false;}}\n"
                + "function mkChain(v){if(!SET.booster&&!SET.skip)return null;"
                + "if(foreign.has(v))return null;"
                + "try{var C=window.AudioContext||window.webkitAudioContext;if(!C)return null;"
                + "var ctx=new C();var src;"
                + "boltBusy=true;try{src=ctx.createMediaElementSource(v);}finally{boltBusy=false;}"
                + "var hp=ctx.createBiquadFilter();hp.type='highpass';hp.frequency.value=90;"
                + "var ls=ctx.createBiquadFilter();ls.type='lowshelf';ls.frequency.value=300;"
                + "var p1=ctx.createBiquadFilter();p1.type='peaking';p1.frequency.value=1200;p1.Q.value=0.8;"
                + "var p2=ctx.createBiquadFilter();p2.type='peaking';p2.frequency.value=2200;p2.Q.value=0.9;"
                + "var p3=ctx.createBiquadFilter();p3.type='peaking';p3.frequency.value=3500;p3.Q.value=1.2;"
                + "var gain=ctx.createGain();gain.gain.value=1;"
                + "src.connect(hp);hp.connect(ls);ls.connect(p1);p1.connect(p2);p2.connect(p3);p3.connect(gain);gain.connect(ctx.destination);"
                // v1.3.79 — THE SILENCE SKIPPER'S EAR: an AnalyserNode tapped
                // in parallel (p3 -> an, no destination edge — analysers are
                // sinks). Zero audio effect; the skip loop reads RMS off it.
                + "var an=null;try{an=ctx.createAnalyser();an.fftSize=1024;p3.connect(an);}catch(x){}"
                + "var c={ctx:ctx,gain:gain,hp:hp,eq:[ls,p1,p2,p3],an:an,connected:true};chains.set(v,c);try{skEls.add(v);}catch(x){}applyTo(v);return c;}catch(e){return null;}}\n"
                + "function applyTo(v){if(!SET.booster&&!SET.skip)return;var c=chains.get(v);try{"
                // v1.3.79 — ONE RATE AUTHORITY: base speed x skip factor, so
                // the skipper never fights the speed slider (the skipper
                // only touches v.__boltSk, applyTo computes the product).
                // v1.3.84 — THE FACTOR IS RELATIVE (the field report: "make
                // the skip silence relative, like 4 times of what speed I am
                // watching — 1x base skips at 4x, 1.5x base skips at 6x"):
                // 2.5 -> 4, so silence always rides at base x 4 whatever the
                // slider says.
                // v1.3.87 — THE FACTOR IS A SETTING (the field report: "I
                // think relative 4x is a bit too fast, maybe relative 3x
                // would be better. Even better, give control options …
                // relative 1x-8x"): SET.kf carries it (Prefs skipFactor,
                // default 3, range 1-8, tuned from the media sheet and
                // Settings → Media).
                + "var want=(SET.speed||1)*(v.__boltSk?(SET.kf||3):1);"
                + "if(v.playbackRate!==want){v.playbackRate=want;try{v.preservesPitch=true;}catch(e){}}"
                + "if(!c||!SET.booster){return;}\n"
                + "c.gain.gain.value=Math.max(1,SET.vol/100);\n"
                + "var on=!!SET.vocal;\n"
                + "c.hp.frequency.value=on?90:10;\n"
                + "c.gain.gain.value=on?(Math.max(1,SET.vol/100)*1.6):Math.max(1,SET.vol/100);\n"
                + "c.eq[0].gain.value=on?4:0;c.eq[1].gain.value=on?4.5:0;c.eq[2].gain.value=on?7:0;c.eq[3].gain.value=on?5.5:0;\n"
                + "}catch(e){}}\n"
                + "function ensureChain(v){if(!SET.booster&&!SET.skip)return null;if(foreign.has(v))return null;var c=chains.get(v);if(c)return c;"
                + "if(!sameOrigin(v))return null;var nc=mkChain(v);if(nc){try{nc.ctx.resume();}catch(e){}}return nc;}\n"
                // ---- element discovery (booster EQ surface) ----
                // detection itself is event-driven (see below); this scan only
                // ensures every media element has the booster applied.
                + "var vids=[];function scan(){var n=document.querySelectorAll('video,audio');"
                + "for(var i=0;i<n.length;i++){(function(v){"
                + "if(v.__boltBound)return;v.__boltBound=1;"
                + "applyTo(v);})(n[i]);}vids=n;}\n"
                // v1.3.29 — adaptive scan cadence. The old fixed 1 s
                // setInterval ran a full-document querySelectorAll +
                // per-element applyTo every second forever, hidden or not —
                // pure background CPU on huge SPA pages (and it kept running
                // at full speed under the v1.3.28 always-lie). The loop now
                // self-reschedules: 1 s while visible (booster discovery
                // stays instant), 8 s once the page is REALLY hidden.
                // v1.3.30: hidden-with-media was 3 s — but the scan is only
                // belt-and-braces for the booster (NEW media elements are
                // detected event-driven: capture-phase play/playing listeners
                // call scan()+applyTo on the element itself), so a hidden
                // page gains nothing from 3 s discovery of elements that
                // events already surface. 8 s, flat, while hidden.
                // Function-declaration hoisting makes isReallyHidden()
                // callable here regardless of source order.
                + "function scanTick(){try{scan();for(var i=0;i<vids.length;i++)applyTo(vids[i]);}catch(e){}"
                // v1.3.79: media present -> 1 s (booster/skipper discovery);
                // NO media -> 4 s (a full-document querySelectorAll every
                // second on every page was a permanent renderer-CPU tax —
                // the battery report; event-driven detection covers the
                // transition, the tick is only belt-and-braces)
                + "var d=1000;try{if(!vids.length)d=4000;if(isReallyHidden())d=Math.max(d,8000);}catch(x){}"
                + "setTimeout(scanTick,d);}\n"
                + "setTimeout(scanTick,1000);\n"
                // ================= v1.3.79 THE SILENCE SKIPPER =================
                // LibreTube/NewPipe-style silent-stretch skipping for a
                // WebView browser: the decoder is untouchable, so the viable
                // path is playbackRate-through-silence — the analyser each
                // chain already owns reports RMS; a stretch below the quiet
                // floor for ~350 ms engages 4x RELATIVE to the base speed
                // (1x base -> 4x, 1.5x base -> 6x — the v1.3.84 rule), audio
                // above the floor restores the base speed
                // instantly. Guards: never while paused/seeking; a 120 s
                // continuous-skip cap disengages (a detector failure must
                // never race a whole video); cross-origin direct-file media
                // has no chain (a MediaElementSource on non-CORS media
                // outputs silence — the sameOrigin gate) and is skipped
                // from skipping, by design.
                //
                // v1.3.87 — THE HYSTERESIS OVERHAUL (the field report: "it
                // takes a while to activate but also takes a while to
                // deactivate. As a result I end up hearing a bit of the
                // silence and a portion of the non-silent audio ends up
                // being fast forward"). The old loop ticked every 250 ms:
                // ENGAGEMENT cost = tick + 350 ms hold (up to ~600 ms of
                // silence heard), RELEASE cost = up to one tick (250 ms wall
                // = ~1 s of speech consumed at 4x — the garbled onsets the
                // user reported). The new contract, all four knobs settings
                // (ms chosen over seconds — these are sub-second values,
                // seconds would force decimals):
                //   SET.kf  — skip factor, 1-8x RELATIVE to base (default 3)
                //   SET.ska — START AFTER: ms of quiet before engaging
                //             (default 200; 50-2000)
                //   SET.skb — STOP BEFORE: ms rewound when audio returns, so
                //             the onset that was consumed at high speed
                //             replays clean (default 150; 0-600)
                //   SET.skm — IGNORE SILENCES shorter than this many ms
                //             (default 400; 100-3000): measured in CONTENT
                //             time; a stretch that proves shorter UNDOS the
                //             whole skip (rewind to its start) and bans the
                //             region until playback passes the onset — no
                //             skip/rewind loop.
                // The tick itself drops to 60 ms while any element has a
                // chain (400 ms idle polling until one appears): reaction
                // latency ~80 ms + the analyser's 21 ms window, so at 3x
                // only ~240 ms of onset content rides the skip — and skb
                // rewinds it. Smooth, LibreTube-grade.
                + "var skQuiet=new WeakMap(),skSince=new WeakMap();"
                // the ITERABLE registry: chains itself is a WeakMap (no
                // enumeration, by design) — a parallel Set of the elements
                // that have chains. It dies with the page's JS context (no
                // cross-page leak); dead elements inside a long-lived page
                // are pruned by the isConnected check each tick.
                + "var skEls=new Set();"
                // one live loop at most (armSkip can fire from several paths)
                + "var skLoopOn=false;"
                + "function skSet(v,on){try{if(!!v.__boltSk===on)return;v.__boltSk=on?1:0;applyTo(v);}catch(e){}}"
                + "function skTick(){try{"
                + "try{ctxHeal();}catch(x){}"
                + "if(!SET.skip){skLoopOn=false;skEls.forEach(function(v){skSet(v,false);});return;}"
                + "var now=Date.now();var live=0;"
                + "skEls.forEach(function(v){try{"
                + "var c=chains.get(v);if(!c)return;"
                // v1.4.37-beta21 (P4, serial audit) — THE REAL PRUNE: the
                // old body only `return`ed on !v.isConnected, but skEls is
                // a strong Set — a detached <video> (an SPA swapping
                // players per track) kept its whole AudioContext chain
                // (context+source+filter graph+analyser) reachable for the
                // page's life; the contexts pile up until Chromium's
                // per-document budget refuses new ones and boost/skip
                // dies for the rest of the page. DELETE, never skip.
                + "if(!v.isConnected){skEls['delete'](v);try{skQuiet['delete'](v);}catch(x){}try{skSince['delete'](v);}catch(x){}return;}"
                + "if(v.paused||v.seeking){skSet(v,false);skQuiet['delete'](v);return;}"
                + "live++;"
                + "var an=c.an;if(!an)return;"
                // v1.3.89 — the buffer is REUSED per chain: the old
                // new-Float32Array(1024) per element PER TICK was ~16
                // allocations/s of pure GC churn while media played.
                + "if(!c.skBuf){try{c.skBuf=new Float32Array(an.fftSize);}catch(x){return;}}"
                + "var buf=c.skBuf;"
                + "try{an.getFloatTimeDomainData(buf);}catch(x){return;}"
                + "var sum=0;for(var i=0;i<buf.length;i++)sum+=buf[i]*buf[i];"
                + "var rms=Math.sqrt(sum/buf.length);"
                + "if(rms<0.006){"
                + "if(!skQuiet.has(v)){skQuiet.set(v,now);try{v.__boltSilT=v.currentTime;}catch(x){}}"
                + "if(now-skQuiet.get(v)>(SET.ska||200)){"
                // the short-silence ban: a stretch that proved < SET.skm was
                // undone; do not re-engage until playback is past its onset
                // (otherwise skip->rewind->skip loops on the same gap)
                + "var ban=(typeof v.__boltSkBan==='number')?v.__boltSkBan:-1;"
                + "if(ban>=0&&v.currentTime<ban){skQuiet.set(v,now);return;}"
                // 120 s continuous-skip safety cap: a stuck detector must
                // never fast-forward a whole video — restore 1x and disarm
                // until real audio returns (skSince keeps the stamp)
                + "if(v.__boltSk&&skSince.has(v)&&now-skSince.get(v)>120000){skSet(v,false);skSince.set(v,now+1e15);return;}"
                + "if(!v.__boltSk){skSet(v,true);skSince.set(v,now);try{v.__boltSkT=v.currentTime;}catch(x){}}}"
                + "}else{"
                + "skQuiet['delete'](v);skSince['delete'](v);"
                + "if(v.__boltSk)"
                // v1.3.87 — THE ONSET REWIND (runs BEFORE skSet clears the
                // flag; currentTime math uses the skip's own stamps).
                // UNITS: currentTime is SECONDS, the knobs are MS — convert
                // at the boundary (the T38 gate caught the raw compare).
                + "{try{"
                + "var sil=(typeof v.__boltSilT==='number'&&isFinite(v.__boltSilT)&&isFinite(v.currentTime))?(v.currentTime-v.__boltSilT)*1000:0;"
                + "if(isFinite(v.currentTime)&&v.currentTime>0&&isFinite(v.duration)&&v.duration>0){"
                + "if(sil>0&&sil<(SET.skm||400)&&typeof v.__boltSkT==='number'&&isFinite(v.__boltSkT)&&v.__boltSkT<v.currentTime){"
                // TOO SHORT TO BOTHER: undo the whole skip — replay the gap
                // at base speed; ban the region until the onset passes
                + "v.__boltSkBan=v.currentTime+0.05;v.currentTime=v.__boltSkT;"
                + "}else{var back=(SET.skb||0)/1000;"
                + "if(back>0){var tgt=v.currentTime-back;"
                + "if(typeof v.__boltSkT==='number'&&isFinite(v.__boltSkT)&&tgt<v.__boltSkT)tgt=v.__boltSkT;"
                + "if(tgt>0)v.currentTime=tgt;}}"
                + "v.__boltSkT=undefined;}"
                + "}catch(x){}}"
                + "skSet(v,false);}"
                + "}catch(e){}});"
                + "}catch(e){}"
                // v1.3.87 — the cadence law: reaction latency is THE
                // feature. v1.3.89 — the ADAPTIVE law: the flat 60ms ran
                // even when every element was PAUSED and even while the
                // page sat HIDDEN in the background — a 16 Hz timer chain
                // that keeps the renderer awake and fights Chromium's
                // hidden-page throttling (battery report). Cadence now
                // follows the real state: 60ms only while an element is
                // ACTIVELY playing and the page is visible; 250ms while
                // playing in the background (the skipper still works, just
                // relaxed); 1s when elements exist but nothing plays;
                // 400ms until one appears (armSkip only starts the loop).
                + "var hid=false;try{hid=isReallyHidden();}catch(x){}"
                + "setTimeout(skTick,live&&!hid?60:live?250:skEls.size?1000:400);}\n"
                + "function armSkip(){try{if(SET.skip){if(!skLoopOn){skLoopOn=true;skTick();}}else{skEls.forEach(function(v){skSet(v,false);});}}catch(e){}}"
                // v1.3.90 — THE CONTEXT SELF-HEAL. mkChain routes a media
                // element through its own AudioContext (the booster EQ /
                // skipper analyser); a SUSPENDED context takes the element's
                // audio WITH it — no sound, no pause event, the notification
                // still says playing: the field reads it as "background
                // playback stopped". Chromium may suspend contexts of
                // hidden renderers (our own concealment dispatch hands it the
                // hidden state on purpose), and a suspended graph also
                // FREEZES the analyser (fake silence -> phantom 4x skips).
                // The heal runs from TWO hooks: skTick (any cadence) and —
                // critically — reportTime, which rides timeupdate (a MEDIA
                // event: it keeps firing while the element plays, immune to
                // hidden-page timer throttling). resume() succeeds without
                // a fresh gesture on a page with sticky activation (the
                // user pressed play there); when it does NOT, the report
                // carries ok:0 and Java rolls concealment back (the
                // always-lie restores working audio, the v1.3.29 contract).
                + "function ctxHeal(){try{"
                + "if(!skEls.size)return;"
                + "var n=0,still=0;"
                + "skEls.forEach(function(v){try{"
                + "var c=chains.get(v);if(!c||!c.ctx)return;"
                + "if(c.ctx.state!=='running'){n++;"
                + "var p=c.ctx.resume();if(p&&p.catch)p.catch(function(){});"
                + "if(c.ctx.state!=='running')still++;}"
                + "}catch(x){}});"
                + "if(n>0){try{Bolt.mediaEvent('ctxheal','{\"n\":'+n+',\"ok\":'+(still>0?0:1)+'}');}catch(x){}}"
                + "}catch(x){}}"
                + "armSkip();\n"
                // gesture unlock for AudioContext (user gesture starts the context)
                + "var lastGesture=0;\n"
                + "function onGesture(){lastGesture=Date.now();"
                // v1.3.68 — a REAL page gesture while a PiP session is
                // armed re-opens the exit gate (interactive surfaces keep
                // their exit button) and momentarily disarms the pause
                // gate's page-pause swallow (a tap on the page's own pause
                // button must work on 12+ expanded PiP). Android 10 PiP
                // never gestures, so neither escape ever fires there.
                + "try{if(window.__boltpip)window.__boltPipG=1;}catch(x){}"
                + "if(gesture)return;gesture=true;"
                + "for(var i=0;i<vids.length;i++){var c=chains.get(vids[i]);if(c){try{c.ctx.resume().then(function(){for(var j=0;j<vids.length;j++)applyTo(vids[j]);});}catch(e){}}}}\n"
                + "document.addEventListener('touchstart',onGesture,true);\n"
                + "document.addEventListener('click',onGesture,true);\n"
                + "document.addEventListener('keydown',onGesture,true);\n"
                // ================= background spoof (v1.3.13) =================
                // While the app is backgrounded the page must keep believing it
                // is focused and visible: players pause on hidden/blur/hasFocus,
                // and that is what killed background playback on most sites.
                // Everything is installed ONLY while SET.bgPlay is on, and only
                // ACTS while the page is really hidden — foreground behaviour is
                // byte-for-byte normal.
                + "var spoofOn=!!SET.bgPlay;var realHiddenGet=null;var overrides=[];\n"
                + "function isReallyHidden(){try{if(realHiddenGet)return !!realHiddenGet.call(document);}catch(e){}return false;}\n"
                + "function captureRealHidden(){try{var d=null;"
                + "try{if(typeof Document!=='undefined'&&Document.prototype)d=Object.getOwnPropertyDescriptor(Document.prototype,'hidden');}catch(x){d=null;}"
                + "if(!d||!d.get)d=Object.getOwnPropertyDescriptor(document,'hidden');"
                + "if(d&&d.get)realHiddenGet=d.get;}catch(e){}}\n"
                + "function defGetter(obj,name,value){try{var d=Object.getOwnPropertyDescriptor(obj,name);"
                + "Object.defineProperty(obj,name,{configurable:true,enumerable:true,get:function(){return value;}});"
                + "overrides.push({obj:obj,name:name,orig:d?d.get:undefined,had:!!d});}catch(e){}}\n"
                + "function applyGetters(){captureRealHidden();"
                + "defGetter(document,'hidden',false);"
                + "defGetter(document,'webkitHidden',false);"
                + "defGetter(document,'visibilityState','visible');"
                + "defGetter(document,'webkitVisibilityState','visible');"
                + "try{var origHasFocus=document.hasFocus?document.hasFocus:null;"
                + "document.hasFocus=function(){return true;};"
                + "overrides.push({obj:document,name:'hasFocus',fn:origHasFocus,isFn:true});}catch(e){}}\n"
                + "function unspoof(){try{for(var i=overrides.length-1;i>=0;i--){var o=overrides[i];try{"
                + "if(o.isFn){if(o.fn){o.obj[o.name]=o.fn;}else{delete o.obj[o.name];}}\n"
                + "else if(o.had&&o.orig){Object.defineProperty(o.obj,o.name,{configurable:true,enumerable:true,get:o.orig});}\n"
                + "else{delete o.obj[o.name];}}catch(x){}}overrides.length=0;}catch(e){}}\n"
                // away-events: page-level visibilitychange/blur/pagehide/freeze are
                // swallowed ONLY while the page is really hidden (players never see
                // them). Element-level blur (inputs) always passes through.
                + "var SWALLOWED={visibilitychange:1,webkitvisibilitychange:1,blur:1,pagehide:1,freeze:1,unload:1};\n"
                // v1.3.67 — LAYER 2: THE REACTION MUTES. The same wrapping
                // machinery, gated on the PiP session instead of real-hidden:
                // while window.__boltpip is armed, fullscreenchange /
                // webkitfullscreenchange are not delivered to page handlers
                // (a fullscreen exit that does reach the renderer inside
                // PiP never reaches the player's state machine — it cannot
                // pivot to inline-and-pause); once the in-PiP custom-view
                // death has run (Java sets window.__boltpipx=1 in
                // hideCustomViewInternal's inPip branch), resize /
                // orientationchange are muted too (the post-exit relayout
                // reactions — exactly the v1.3.66 handoff's named next
                // lever). unpinJs disarms both AND dispatches one synthetic
                // resize + fullscreenchange so the page resyncs from live
                // DOM state instead of locking on a stale one. Desktop is
                // untouched: its custom view survives PiP (no death, no
                // __boltpipx) and no fullscreenchange fires while armed.
                // v1.3.68 — THE BLUR MUTE. In PiP the activity window
                // LOSES KEY FOCUS and the page really does receive a
                // window blur — the away-event swallow only acts while the
                // page is REALLY hidden (in PiP the renderer stays visible,
                // so blur passed straight through to the player). The
                // mobile player is the blur-reacting class (a mobile
                // app-like player pauses when focus leaves; the desktop
                // player ignores it — the whole mobile/desktop split), and
                // blur is the remaining unnuted trigger that fits the
                // v1.3.67 timing (pause ~420 ms into PiP, custom view
                // still up, first exit already gated). While the session
                // is armed, page-level blur (target window/document —
                // element-level blur like form fields ALWAYS passes) is
                // not delivered. Desktop: the armed set was already a
                // field-proven no-op there (no fullscreenchange, no exits,
                // no pauses in the v1.3.67 desktop log) — a blur the
                // desktop player ignores adds nothing to mute.
                + "var PIPSET={fullscreenchange:1,webkitfullscreenchange:1,resize:1,orientationchange:1,blur:1};\n"
                + "function pipMuted(type,ev){try{"
                + "if(type==='fullscreenchange'||type==='webkitfullscreenchange')"
                + "return !!window.__boltpip;"
                // v1.3.69 — the RESYNC EXEMPTION: an event marked __boltRS
                // (PipVideo.pinJs's one post-arm synthetic resize) passes
                // even while the armed mutes hold — the player's gY must
                // re-read the (spoofed) window size and un-latch its
                // pictureInPicture premise; every UNmarked resize stays
                // muted exactly as v1.3.67 shipped it.
                + "if(type==='resize'||type==='orientationchange'){"
                + "if(ev&&ev.__boltRS)return false;"
                + "if(window.__boltpipx)return true;"
                // v1.4.7 — THE BACKGROUND-ROTATION MUTE (the "background
                // video playback stops when I rotate phone to landscape,
                // only plays in portrait" report): while the page is REALLY
                // HIDDEN with the spoof engaged (the background-playback
                // state — exactly the gate the away-events die at), a
                // resize/orientationchange arriving from the device rotation
                // must never reach the player's reaction handlers: the
                // mobile player class pivots its layout on these events and
                // pauses while invisible (the same reaction family the PiP
                // mutes were built for), and the page-side sentinel's 30 s
                // window is long gone by the time anyone rotates a phone.
                // The rotation is invisible-to-invisible noise; the player
                // re-syncs from the live window size on the foreground
                // return (BrowserActivity dispatches one marked __boltRS
                // resize when the orientation changed while away).
                + "if(spoofOn&&typeof isReallyHidden==='function'&&isReallyHidden())return true;"
                + "return false;}"
                + "if(type==='blur'){"
                + "if(!window.__boltpip)return false;"
                + "var bt=(ev&&ev.target);"
                + "return !bt||bt===window||bt===document;}}catch(x){}return false;}\n"
                + "function wrapHandler(handler){return function(ev){try{"
                + "if(spoofOn&&ev&&isReallyHidden())return;"
                + "if(ev&&pipMuted(ev.type,ev))return;"
                + "}catch(x){}"
                + "if(typeof handler==='function')return handler.call(this,ev);"
                + "if(handler&&typeof handler.handleEvent==='function')return handler.handleEvent(ev);};}\n"
                + "function capFlag(o){if(o===true)return true;return !!(o&&o.capture);}\n"
                + "var wrapMap=new Map();var rawDocAdd=null,rawWinAdd=null;\n"
                // v1.4.37-beta21 (P4, serial audit) — THE IDENTITY KEY: the old
                // key was type+'|'+capture+'|'+String(handler) — two DISTINCT
                // handlers with the same toString (every bound function reads
                // "function () { [native code] }") collided, so removing the
                // first removed the SECOND page handler's wrapper instead and
                // the first kept firing forever. Keying by the handler OBJECT
                // (a WeakMap per type+capture) can never collide.
                + "function wKey(t,opts){var k=t+'|'+capFlag(opts);var m=wrapMap.get(k);"
                + "if(!m){m=new WeakMap();wrapMap.set(k,m);}return m;}\n"
                + "function hookEvents(){[document,window].forEach(function(t){try{"
                + "var origAdd=t.addEventListener.bind(t);var origRemove=t.removeEventListener.bind(t);"
                + "if(t===document)rawDocAdd=origAdd;else rawWinAdd=origAdd;"
                + "t.addEventListener=function(type,handler,opts){try{"
                + "if(handler&&(PIPSET[type]||(spoofOn&&SWALLOWED[type]))){"
                + "var wrapped=wrapHandler(handler);wKey(type,opts).set(handler,wrapped);return origAdd(type,wrapped,opts);}}catch(x){}"
                + "return origAdd(type,handler,opts);};"
                + "t.removeEventListener=function(type,handler,opts){try{"
                + "var m=wrapMap.get(type+'|'+capFlag(opts));var wrapped=m?m.get(handler):null;"
                + "if(wrapped){m['delete'](handler);origRemove(type,wrapped,opts);return;}}catch(x){}"
                + "return origRemove(type,handler,opts);};}catch(e){}});}\n"
                // capture stoppers: registered through the PRISTINE addEventListener
                // so the wrapper above can never swallow the stoppers themselves
                // (that self-swallow bug re-enabled site pause handlers after a
                // settings toggle round-trip — caught by the mock-DOM tests).
                + "function awayStopper(ev){try{if(!spoofOn)return;"
                + "var tg=ev.target;if(tg!==window&&tg!==document)return;"
                + "if(isReallyHidden()){ev.stopImmediatePropagation();ev.stopPropagation();}}catch(e){}}\n"
                + "function hookStoppers(){Object.keys(SWALLOWED).forEach(function(t){try{"
                + "var docAdd=rawDocAdd||document.addEventListener.bind(document);docAdd.call(document,t,awayStopper,true);}catch(x){}"
                + "try{var winAdd=rawWinAdd||window.addEventListener.bind(window);winAdd.call(window,t,awayStopper,true);}catch(x){}});}\n"
                // rAF diversion: hidden pages never fire rAF; some players drive
                // buffering loops off rAF and stall without it. Audible pages are
                // exempt from timer throttling so the timers run at full speed —
                // which is exactly why the diversion must NOT tick at frame
                // rate (v1.3.28's 16 ms = 60 JS wakeups/s for an invisible
                // page). 250 ms is plenty for any buffering loop.
                + "function hookRAF(){try{var origRAF=window.requestAnimationFrame?window.requestAnimationFrame.bind(window):null;"
                + "var origCAF=window.cancelAnimationFrame?window.cancelAnimationFrame.bind(window):null;if(!origRAF)return;"
                + "window.requestAnimationFrame=function(cb){if(spoofOn&&isReallyHidden()){"
                + "return setTimeout(function(){try{cb(performance.now());}catch(e){}},250);}return origRAF(cb);};"
                + "window.cancelAnimationFrame=function(id){clearTimeout(id);if(origCAF)origCAF(id);};}catch(e){}}\n"
                + "function applySpoof(){applyGetters();}\n"
                // ================= media tracking (event-driven) =================
                + "var playingSet=new Set();var active=null;var lastState='none';var lastBeat=0;var lastTitle='',lastArt='',lastDur=-1;var lastMeta=0;"
                // v1.4.37-beta90 (P1) — THE METADATA CHASE (the stale-title/
                // stale-total hardening's page half): the 1 Hz/3 s race poll
                // rides timeupdate only, and a track switch's late
                // loadedmetadata/durationchange can lose the event race (the
                // dedup already saw the new title). A title SWITCH now arms
                // two bounded delayed re-reports (1.2 s + 3.5 s) so the
                // metadata lands even when the beat clock is quiet (SPA
                // autoplay, the background transition gap). Replaced on each
                // switch; never stacks.
                + "var mch1=0,mch2=0;"
                + "function armMetaChase(){try{clearTimeout(mch1);clearTimeout(mch2);"
                + "mch1=setTimeout(function(){try{report(true);}catch(e){}},1200);"
                + "mch2=setTimeout(function(){try{report(true);}catch(e){}},3500);}catch(x){}}\n"
                // v1.3.29 — concealment sentinel state: wasHidden tracks the
                // NATIVE visibility flip (with the spoof armed, the only way a
                // page goes really-hidden is the Java-side concealment
                // dispatch); cs* = the bounded auto-resume that must survive
                // it. safePlay/report are hoisted function declarations.
                + "var wasHidden=false,csUntil=0,csTries=0,csTimer=null,csFlipAt=0;\n"
                + "function csArm(){csUntil=Date.now()+30000;csTries=0;}\n"
                + "function csStop(){if(csTimer){clearTimeout(csTimer);csTimer=null;}csUntil=0;}\n"
                + "function csFight(el){\n"
                + "if(csTimer)clearTimeout(csTimer);\n"
                + "var delay=csTries===0?250:(csTries===1?800:1500);\n"
                + "csTimer=setTimeout(function(){try{\n"
                + "if(!el.isConnected){csStop();return;}\n"
                // an ENDED element must never be restarted by the sentinel —
                // that would replay the previous video over the queue advance
                + "if(el.ended){csStop();report();return;}\n"
                + "if(!el.paused){csStop();report(true);return;}\n"
                // v1.3.41 — the silent give-up was the background-play killer:
                // throttled timers (intensive throttling fires ~1/min) made the
                // 30 s window expire before the sentinel ever RAN, and the pause
                // was then respected with the renderer still concealed — dead
                // playback + a dead notification PLAY. An expiry loss is a
                // conceal failure like any other: resume once, roll concealment
                // back (the service latches per version) and report.
                + "if(el.__userPaused){csStop();report();return;}\n"
                + "if(Date.now()>csUntil){csStop();try{safePlay(el);}catch(x){}"
                + "try{Bolt.mediaEvent('concealfail','{}');}catch(x){}try{report();}catch(x){}return;}\n"
                + "csTries++;\n"
                + "if(csTries>3){csStop();try{Bolt.mediaEvent('concealfail','{}');}catch(x){}try{report();}catch(x){}return;}\n"
                + "safePlay(el);csFight(el);\n"
                + "}catch(x){}},delay);}\n"
                // v1.3.66 — THE PiP PLAY SENTINEL. The four-release mobile
                // report ("I press play, it stops instantly" in the floating
                // window, v1.3.63→65) is the mobile player's own logic
                // reversing a play it did not sanction: the element play
                // Bolt's RemoteAction dispatches bypasses the player's state
                // machine, and the v1.3.65 bare-video pin left the player
                // box collapsed under the pinned video. The sentinel fights
                // the reversal while the PiP window is up (window.__boltpip —
                // armed by PipVideo.pinJs, disarmed by unpinJs): every
                // NON-USER pause of the active element gets a bounded
                // re-play, each reported as a 'pipfight' diag event so the
                // next field log carries the evidence. A pause that survives
                // 2.5s of playback or a user-commanded pause is respected
                // immediately; the tries reset the moment a play holds.
                // v1.3.67 — THE BOUND WAS THE PROBLEM. The v1.3.66 log:
                // 'fs pip fight n=1' + the pause still winning = the
                // reversal outlasted 5 tries (~2.1 s). The fight is now 8
                // tries over ~13 s (200/500/900/1300/1800/2400/3000/3000),
                // and a lost fight schedules ONE 15 s re-arm probe: still
                // armed + connected + paused + not user-paused/ended = a
                // fresh burst (a page that pauses once per state change
                // keeps meeting one bounded fight per change — it can never
                // win by out-waiting a session again). The 'pipfight'
                // events now carry the decoder payload (pipEvt): the
                // pause's JS stack when one was recorded (js=1 st=… — the
                // pausing module, NAMED) or js=0 (no JS caller = a
                // renderer-side pause — a different bug class entirely).
                + "var pipTries=0,pipTimer=null,pipHeld=0,pipDoneAt=0;\n"
                // THE PAUSE GATE's state: pipGateN counts swallows this
                // session; pipGateAt is the rolling window the rate limiter
                // reads; pipGateCool is the pass-through cooldown.
                + "var pipGateN=0,pipGateAt=[],pipGateCool=0;\n"
                // v1.3.69 — THE RECALIBRATION: the v1.3.68 field log proved
                // the mobile player's anti-PiP poll pauses on EVERY
                // progress tick (~4 Hz — one pauseVideo per tick, base.js
                // bY) — 12-in-3 s was that cadence EXACTLY, so the limiter
                // manufactured the very stutter it existed to bound: ~3 s
                // of gate-held audio, then 5 s of pass-through stutter,
                // forever. The poll itself is now dead at the premise (the
                // outer-size spoof), and the limiter is recalibrated to
                // catch only a TRUE pathological burst (24 swallows inside
                // 2 s = 12 Hz — 3x the poll cadence) with a shorter 3 s
                // cooldown. A steady protective swallow rate can never
                // trip it: at 4 Hz, 24 swallows span 6 s (the 2 s window
                // can never contain them).
                + "function pipGateTripped(){try{"
                + "var now=Date.now();"
                + "if(now<pipGateCool)return true;"
                + "pipGateAt.push(now);"
                + "if(pipGateAt.length>24)pipGateAt.shift();"
                + "if(pipGateAt.length===24&&now-pipGateAt[0]<2000){"
                + "pipGateCool=now+3000;pipGateAt.length=0;return true;}"
                + "return false;}catch(x){return false;}}\n"
                + "function pipEvt(el,n){var st='';"
                + "try{st=String((el&&el.__boltPPS)||'');}catch(x){}"
                // NL = the newline char, built (not escaped) so the JS
                // extractor's unescape can never mangle it into a literal
                // v1.3.68 — THE EXCERPT GREW TEETH: the v1.3.67 field
                // stack truncated at 240 chars after just TWO frames —
                // the full base.js URL ate the budget, and the CALLER of
                // g.fZ.pause (the actual trigger chain) was cut off. Now
                // 7 lines, each frame's long URLs shortened to the file
                // name (base.js:5598:266) and capped at 90 chars, total
                // 320 — the next report names the module AND its caller.
                + "var NL=String.fromCharCode(10);"
                + "if(st){try{"
                + "var fr=st.split(NL).slice(0,7);"
                + "for(var fi=0;fi<fr.length;fi++){"
                + "var ln=String(fr[fi]).replace(/\\s+/g,' ').trim();"
                + "try{var fm=ln.match(/(?:https?:\\/\\/)[^)\\s]*/);"
                + "if(fm){var fu=fm[0];var si=fu.lastIndexOf('/');"
                + "if(si>=0)fu=fu.slice(si+1);ln=ln.replace(fm[0],fu);}}catch(x){}"
                + "fr[fi]=ln.slice(0,90);}"
                + "st=fr.join(' | ').slice(0,320);}catch(x){}}"
                + "try{return JSON.stringify({n:n,js:st?1:0,st:st});}"
                + "catch(x){return '{\"n\":'+n+',\"js\":0,\"st\":\"\"}';}}\n"
                + "function pipDelay(n){return n===0?200:(n===1?500:(n===2?900:"
                + "(n===3?1300:(n===4?1800:(n===5?2400:3000)))));}\n"
                + "function pipFight(el){\n"
                + "if(pipTimer)clearTimeout(pipTimer);\n"
                + "try{if(pipTries>7&&pipDoneAt&&Date.now()-pipDoneAt>15000)pipTries=0;}catch(x){}\n"
                + "var delay=pipDelay(pipTries);\n"
                + "pipTries++;\n"
                + "pipTimer=setTimeout(function(){try{\n"
                + "if(!window.__boltpip){pipTries=0;return;}\n"
                + "if(!el.isConnected){pipTries=0;return;}\n"
                + "if(el.ended||el.__userPaused){pipTries=0;return;}\n"
                + "if(!el.paused){if(Date.now()-pipHeld>2500)pipTries=0;report(true);return;}\n"
                + "if(pipTries>7){pipDoneAt=Date.now();"
                + "try{Bolt.mediaEvent('pipfight',pipEvt(el,pipTries));}catch(x){}try{report();}catch(x){}"
                + "setTimeout(function(){try{"
                + "if(!window.__boltpip)return;"
                + "if(!el.isConnected||el.ended||el.__userPaused)return;"
                + "if(!el.paused)return;"
                + "pipTries=0;pipFight(el);"
                + "}catch(x){}},15000);return;}\n"
                + "safePlay(el);ytApi(el,true);\n"
                + "try{Bolt.mediaEvent('pipfight',pipEvt(el,pipTries));}catch(x){}\n"
                + "pipFight(el);\n"
                + "}catch(x){}},delay);}\n"
                // v1.3.66 — THE PLAYER-API PLAY. YouTube's player exposes
                // playVideo/pauseVideo on the player element itself (the
                // same channel its own buttons use); driving the state
                // machine THROUGH it makes the play one the player
                // sanctioned, instead of an element-level play it reverses.
                // Existence-checked: absent on every non-YouTube page (a
                // no-op there).
                + "function ytApi(v,toPlay){try{\n"
                + "var kp=v.closest?v.closest('.html5-video-player,#movie_player,ytm-video-player,ytd-player'):null;\n"
                + "if(kp&&kp!==v&&typeof kp.playVideo==='function'&&typeof kp.pauseVideo==='function'){\n"
                + "if(toPlay)kp.playVideo();else kp.pauseVideo();return true;}}catch(x){}return false;}\n"
                + "function durOf(el){try{var d=el.duration;if(!isFinite(d)||d<0)d=0;return d;}catch(e){return 0;}}\n"
                + "function prune(){playingSet.forEach(function(el){if(!el.isConnected&&el.paused)playingSet.delete(el);});}\n"
                + "function anyPlaying(){prune();var any=false;playingSet.forEach(function(el){if(!el.paused&&!el.ended)any=true;});return any;}\n"
                + "function playingEl(){prune();var out=null;playingSet.forEach(function(el){if(!el.paused&&!el.ended)out=el;});return out;}\n"
                // v1.3.18 title harvest — priority: page MediaSession metadata
                // (YouTube & major players set it PER VIDEO, SPA-safe) >
                // document.title (updates per SPA nav, " - YouTube" suffix
                // trimmed) > og:title (LAST: set at first page load, NEVER
                // updates during SPA navigation — preferring it is exactly why
                // the notification title stuck on the first video).
                + "function metaTitle(){var t='';try{var m=navigator.mediaSession;if(m&&m.metadata&&m.metadata.title)t=m.metadata.title;}catch(x){}"
                + "if(!t){try{t=document.title||'';}catch(x){}}"
                + "if(!t){try{var og=document.querySelector('meta[property=\"og:title\"],meta[name=\"og:title\"]');if(og&&og.content)t=og.content;}catch(x){}}"
                + "try{t=String(t);var sfx=' - youtube';var low=t.toLowerCase();if(low.length>sfx.length&&low.slice(-sfx.length)===sfx)t=t.slice(0,t.length-sfx.length);}catch(x){}return t;}\n"
                // v1.3.28 — deterministic YouTube artwork source: the watch
                // URL's video id maps straight to i.ytimg.com thumbnails.
                // The page's own metadata plumbing (MediaSession artwork /
                // poster / og:image) can lag seconds behind an SPA autoplay
                // switch or never move at all — the URL changes the INSTANT
                // the next queued video starts, so this channel always
                // matches what is actually playing.
                + "function ytId(){try{var l=location;var h=String(l.hostname||'');"
                + "if(h.indexOf('youtube.com')===-1&&h.indexOf('youtube-nocookie.com')===-1)return '';"
                + "var m=String(l.search||'').match(/[?&]v=([a-zA-Z0-9_-]{6,})/);if(m)return m[1];"
                + "var p=String(l.pathname||'').match(/\\/(?:shorts|embed|live)\\/([a-zA-Z0-9_-]{6,})/);if(p)return p[1];}catch(x){}return '';}\n"
                // v1.3.18 artwork harvest — MediaSession artwork array (pick
                // the largest declared size) > video poster > og:image. Java
                // downloads it for the MediaSession metadata + notification
                // large icon (fading thumbnail look on Android 13+).
                + "function metaArt(){try{var yid=ytId();if(yid)return 'https://i.ytimg.com/vi/'+yid+'/mqdefault.jpg';}catch(x){}"
                + "try{var m=navigator.mediaSession;"
                + "if(m&&m.metadata&&m.metadata.artwork&&m.metadata.artwork.length){var best=null,bw=-1;"
                + "for(var i=0;i<m.metadata.artwork.length;i++){var a=m.metadata.artwork[i];if(!a||!a.src)continue;"
                + "var w=0;try{w=(a.sizes||'').split('x')[0]*1||0;}catch(x){}if(w>=bw){bw=w;best=a;}}"
                + "if(best)return best.src;}}catch(x){}"
                + "try{var pv=playingEl()||(active&&!active.ended?active:null);if(pv&&pv.poster)return pv.poster;}catch(x){}"
                + "try{var oi=document.querySelector('meta[property=\"og:image\"],meta[name=\"og:image\"]');if(oi&&oi.content)return oi.content;}catch(x){}return '';}\n"
                + "function report(force){try{var s=anyPlaying()?'playing':(active&&!active.ended?'paused':'none');"
                + "var t=metaTitle(),ar=metaArt();"
                + "var v=playingEl()||(active&&!active.ended?active:null);"
                + "var d=v?durOf(v):0;"
                // dedup includes title + artwork + DURATION: a video switch
                // on an SPA is often playing→playing with the same title
                // momentarily (metadata races the play event), and the new
                // duration can land last — any of the four changing
                // re-sends, so the notification never shows the previous
                // video's length while the next one plays.
                // beta90 P1 — a TITLE SWITCH arms the chase (the marker
                // must be read BEFORE the lasts update below).
                + "var sw=(t!==lastTitle);"
                + "if(!force&&s===lastState&&t===lastTitle&&ar===lastArt&&d===lastDur)return;lastState=s;lastTitle=t;lastArt=ar;lastDur=d;"
                + "if(sw)try{armMetaChase();}catch(x){}"
                + "var obj={playing:s==='playing',dur:d,pos:v?v.currentTime:0,"
                + "boostable:v?((SET.booster&&sameOrigin(v)&&!foreign.has(v))||!!chains.get(v)):false,"
                + "rate:v?v.playbackRate:1,title:t,art:ar};"
                + "Bolt.mediaEvent('state',JSON.stringify(obj));}catch(e){}}\n"
                + "function reportTime(){try{var v=active;if(!v)return;var now=Date.now();\n"
                // v1.3.29 — detect the concealment flip (native hidden) at
                // full timeupdate cadence, BEFORE any pause it provokes can
                // land: the sentinel must be armed ahead of the fight.
                + "try{var hh=isReallyHidden();if(hh!==wasHidden){wasHidden=hh;csFlipAt=hh?Date.now():0;"
                + "if(hh&&(anyPlaying()||active))csArm();}}catch(x){}\n"
                // v1.3.90 — the context heal rides EVERY timeupdate (see
                // ctxHeal): media events are the one clock hidden-page timer
                // throttling cannot take away while the element plays.
                + "try{ctxHeal();}catch(x){}\n"
                // v1.3.29 — hidden beats are 10 s, not 1 s: every beat is a
                // JS→Java bridge crossing + a media-session binder call +
                // SystemUI churn; while backgrounded nobody needs
                // second-level position (the seekbar extrapolates from the
                // last PlaybackState; the &t= restore tolerates 10 s).
                + "var hid=wasHidden;var minMs=hid?10000:900;\n"
                + "if(now-lastBeat<minMs)return;lastBeat=now;\n"
                // 1 Hz metadata race-poll (chases late SPA title/art/dur —
                // loadedmetadata can land after the play event) visible;
                // 3 s hidden — the poll is several DOM queries each time.
                + "try{if(now-lastMeta>=(hid?3000:1000)){lastMeta=now;\n"
                + "var tt=metaTitle(),aa=metaArt(),dd=durOf(v);\n"
                + "if((tt&&tt!==lastTitle)||(aa&&aa!==lastArt)||(dd>0&&dd!==lastDur))report(true);}}catch(x){}\n"
                + "Bolt.mediaEvent('time',JSON.stringify({pos:v.currentTime||0,dur:durOf(v),rate:v.playbackRate||1}));}catch(e){}}\n"
                + "function onMediaEvent(ev){try{var el=ev.target;"
                + "if(!el||!(el.tagName==='VIDEO'||el.tagName==='AUDIO'))return;var type=ev.type;"
                + "if(type==='play'||type==='playing'){playingSet.add(el);active=el;scan();"
                // v1.3.79: a starting element needs its graph when ANY live
                // feature wants one — vol>100/vocal (the booster) OR skip
                // (the analyser). Without this, skip-on with plain volume
                // never built a chain and the skipper had no ear.
                + "if((SET.vol>100||SET.vocal||SET.skip)&&!chains.get(el))ensureChain(el);"
                + "applyTo(el);pipHeld=Date.now();report(true);}"
                + "else if(type==='pause'){\n"
                // v1.3.66 — the PiP play sentinel runs FIRST (a pause while
                // the floating window is up is the mobile reversal unless
                // the user asked for it); the concealment sentinel keeps
                // the really-hidden case for itself (mutually exclusive in
                // practice — pipWatch keeps a watched renderer visible —
                // but the guard keeps the layers honest)
                + "try{if(window.__boltpip&&!(spoofOn&&isReallyHidden())&&active===el&&!el.__userPaused){pipFight(el);return;}}catch(x){}\n"
                // v1.3.29 — concealment sentinel: a NON-USER pause while the
                // page is REALLY hidden can only be the concealment flip
                // fighting back (Chromium or the page objecting to the
                // renderer going hidden — the exact v1.3.13-era failure the
                // always-lie was built to avoid). Fight it, bounded; the
                // pause is only REPORTED (respected) if it wins, was
                // user-commanded, or lands outside the fight window.
                // v1.3.41 — the old (window || flip<5 s) gate missed every
                // DELAYED pause throttled timers delivered long after the flip —
                // those were respected as final while concealment kept the
                // renderer hidden. ANY non-user pause of the active element
                // while REALLY hidden is the concealment fighting back: re-arm
                // (if expired) and fight. A user pause still wins immediately.
                + "try{if(spoofOn&&isReallyHidden()&&active===el&&!el.__userPaused){\n"
                + "if(Date.now()>csUntil)csArm();csFight(el);return;}}catch(x){}\n"
                + "if(active===el||!anyPlaying())report();}\n"
                + "else if(type==='ended'||type==='emptied'){playingSet.delete(el);if(active===el){active=null;report();}}"
                + "else if(type==='loadedmetadata'||type==='durationchange'||type==='ratechange'){if(el===active)report(true);}}"
                + "catch(e){}}\n"
                + "['play','playing','pause','ended','emptied','loadedmetadata','durationchange','ratechange']"
                + ".forEach(function(t){document.addEventListener(t,onMediaEvent,true);});\n"
                + "document.addEventListener('timeupdate',function(ev){try{var el=ev.target;"
                + "if(el!==active||el.tagName!=='VIDEO'&&el.tagName!=='AUDIO')return;reportTime();}catch(e){}},true);\n"
                // ================= commands from Java =================
                + "function safePlay(v){try{var pr=v.play();if(pr&&pr.catch)pr.catch(function(){});}catch(e){}}\n"
                + "function mediaTarget(){return active||playingEl()||vids[0];}\n"
                // v1.4.37-beta90 (P1) — THE NEXT/PREVIOUS VIDEO (the owner's
                // order: the notif prev/next + the session skip callbacks
                // drive the page's own queue — never the ±10 s seek).
                // LAYERED, each layer verifiable from the outcome line:
                //   api — the YouTube player object's own nextVideo() /
                //         previousVideo() (the documented player API; works
                //         desktop + mobile players, the queue's own order);
                //   dom — the desktop .ytp-next-button fallback (aria-disabled
                //         honored); prev has no DOM control — api only;
                //   none — the honest no-op (the outcome line names it; the
                //         next field log tells us which layer the owner's
                //         device needs). Never a guess: no fuzzy aria-label
                //         walks that could click a random "Next" button on
                //         an arbitrary site.
                + "function skipVideo(dir){try{"
                + "var kp=document.querySelector('#movie_player,.html5-video-player,ytm-video-player,ytd-player');"
                + "if(kp){var f=dir==='next'?'nextVideo':'previousVideo';"
                + "if(typeof kp[f]==='function'){kp[f]();return 'api';}}}catch(x){}"
                + "try{if(dir==='next'){var nb=document.querySelector('.ytp-next-button');"
                + "if(nb&&nb.getAttribute('aria-disabled')!=='true'&&!nb.hasAttribute('disabled')){nb.click();return 'dom';}}}catch(x){}"
                + "return 'none';}\n"
                + "window.__boltCmd=function(cmd,arg){try{"
                + "if(cmd==='next'||cmd==='prev'){var via=skipVideo(cmd);"
                + "try{Bolt.mediaEvent('skip',JSON.stringify({dir:cmd,via:via}));}catch(x){}return;}"
                + "var v=mediaTarget();if(!v)return;"
                + "if(cmd==='toggle'){if(!v.paused){v.__userPaused=true;v.pause();ytApi(v,false);}else{v.__userPaused=false;safePlay(v);ytApi(v,true);}}"
                + "else if(cmd==='play'){v.__userPaused=false;safePlay(v);ytApi(v,true);}"
                + "else if(cmd==='pause'){v.__userPaused=true;v.pause();ytApi(v,false);}"
                + "else if(cmd==='stop'){v.__userPaused=true;try{v.pause();}catch(e){}ytApi(v,false);}"
                + "else if(cmd==='seek'){if(isFinite(arg))v.currentTime=Math.max(0,Math.min(v.duration||1e9,v.currentTime+arg));}"
                + "else if(cmd==='seekTo'){if(isFinite(arg))v.currentTime=Math.max(0,Math.min(v.duration||1e9,arg));}"
                + "else if(cmd==='speed'){SET.speed=arg;v.playbackRate=arg;try{v.preservesPitch=true;}catch(e){}applyTo(v);}"
                + "else if(cmd==='vol'){SET.vol=arg;if((SET.vol>100||SET.vocal)&&!chains.get(v))ensureChain(v);applyTo(v);}"
                + "else if(cmd==='vocal'){SET.vocal=!!arg;if((SET.vol>100||SET.vocal)&&!chains.get(v))ensureChain(v);applyTo(v);}"
                + "else if(cmd==='skip'){SET.skip=!!arg;if(SET.skip&&!chains.get(v))ensureChain(v);armSkip();applyTo(v);}"
                + "report(true);}catch(e){}}\n"
                // settings push (live toggle from the settings pages)
                + "window.__boltSetMedia=function(json){try{var c=JSON.parse(json);var wasBg=!!SET.bgPlay;"
                + "SET=c;"
                + "if(SET.bgPlay&&!spoofOn){spoofOn=true;applySpoof();}"
                + "else if(!SET.bgPlay&&spoofOn){spoofOn=false;unspoof();}"
                + "armSkip();"
                + "scan();for(var i=0;i<vids.length;i++)applyTo(vids[i]);}catch(e){}}\n"
                // service asks for a full state push right after (re)creation
                + "window.__boltReport=function(){try{report(true);}catch(e){}}\n"
                // ---- cookie blocker (per-site) ----
                + "if(SET.noCookies){try{document.__defineGetter__('cookie',function(){return '';});"
                + "document.__defineSetter__('cookie',function(){});}catch(e){}}\n"
                // ---- element inspector ----
                // v1.4.37-beta20 (P3) — THE LIVE HANDLE: the pick stamps the
                // element with a data-bolt-pick id, exposes it as window.$0
                // (Chrome's DevTools convention — the Console's eval prompt
                // and the Elements editor both address the last pick), and
                // the id rides the pick report so the Elements tab can
                // act on THIS element across the activity boundary.
                + "window.__boltInspect=function(on){try{if(on){window.__insp=1;document.addEventListener('click',function(e){"
                + "if(!window.__insp)return;e.preventDefault();e.stopPropagation();"
                + "var el=e.target;if(!el||!el.tagName)return;"
                + "var sel=el.tagName.toLowerCase();if(el.id)sel+='#'+el.id;"
                + "if(el.className&&typeof el.className==='string'){var cs=el.className.trim().split(/\\s+/).slice(0,3).join('.');if(cs)sel+='.'+cs;}"
                + "var pid=String(Date.now()%100000)+'-'+Math.floor(Math.random()*1000);"
                + "try{el.setAttribute('data-bolt-pick',pid);window.__boltPid=pid;window.$0=el;}catch(x){}"
                + "var info={tag:el.tagName.toLowerCase(),id:el.id||'',cls:(typeof el.className==='string'?el.className:'').slice(0,120),"
                + "w:el.offsetWidth,h:el.offsetHeight,sel:sel,pick:pid,"
                + "text:(el.textContent||'').trim().slice(0,80)};"
                + "var old=document.getElementById('__boltOutline');if(old)old.remove();"
                + "var o=document.createElement('div');o.id='__boltOutline';o.style.cssText='position:fixed;pointer-events:none;z-index:2147483647;border:2px solid #7C4DFF;background:rgba(124,77,255,0.15)';"
                + "var r=el.getBoundingClientRect();o.style.left=r.left+'px';o.style.top=r.top+'px';o.style.width=r.width+'px';o.style.height=r.height+'px';"
                + "document.documentElement.appendChild(o);"
                + "Bolt.inspectorPick(JSON.stringify(info));},true);}else{window.__insp=0;"
                + "var o=document.getElementById('__boltOutline');if(o)o.remove();}}catch(e){}};\n"
                // v1.4.37-beta95 — THE JVM-EMITTED JAVASCRIPT LAW: every separator in this
                // Java string builder must decode to an actual JS line break. A
                // literal backslash+n between statements makes the whole core
                // fail parsing before window.__boltZap is defined.
                // ---- v1.4.37-beta93 — THE CLICK-TO-SELECT ELEMENT PICKER
                // A tap/click selects the exact element and leaves a clear
                // green outline around it before any blocking action. Toolbar
                // descendants are excluded; Block and Cancel both disarm.
                + "window.__boltZap=function(on){try{"
                + "if(on){window.__zapOn=1;window.__zapEl=null;"
                + "document.addEventListener('click',__zc,true);"
                + "}else{window.__zapOn=0;window.__zapEl=null;"
                + "document.removeEventListener('click',__zc,true);"
                + "window.__zapHiEl=null;__zclean();}}catch(e){}};\n"
                + "function __zui(el){while(el){if(el.id&&el.id.indexOf('__boltZ')===0)return true;"
                + "el=el.parentElement;}return false;}\n"
                + "function __zsafe(s){return /^[A-Za-z_][A-Za-z0-9_-]{0,79}$/.test(s);}"
                + "var __zq=String.fromCharCode(34);"
                + "function __zid(s,tag){if(!s||!__zsafe(s))return '';var m=/[0-9]{5,}/.exec(s);"
                + "if(!m)return tag+'#'+s;var pre=s.slice(0,m.index),post=s.slice(m.index+m[0].length);"
                + "if(pre.length<3)return '';var q=tag+'[id^=\"'+pre+'\"]';"
                + "if(post)q+='[id$=\"'+post+'\"]';return q;}"
                + "function __zseg(el){var tag=(el.tagName||'').toLowerCase();if(!tag)return '*';"
                + "var iz=el.id?__zid(el.id,tag):'';if(iz)return iz;"
                + "var aa=['data-ad-slot','data-ad-unit','data-ad-container','data-testid','data-google-query-id','aria-label','data-ad-client','data-ad-format'];"
                + "for(var a=0;a<aa.length;a++){var v=el.getAttribute(aa[a]);"
                + "if(v&&v.length<=80&&/^[A-Za-z0-9_-]+$/.test(v))return tag+'['+aa[a]+'=\\\"'+v+'\\\"]';}"
                + "var cs=[];var cl=(typeof el.className==='string'?el.className:'').trim().split(/\\s+/);"
                + "for(var i=0;i<cl.length&&cs.length<2;i++){if(__zsafe(cl[i]))cs.push(cl[i]);}"
                + "if(cs.length)return tag+'.'+cs.join('.');"
                + "var wa=['role','name'];for(var a2=0;a2<wa.length;a2++){var v2=el.getAttribute(wa[a2]);"
                + "if(v2&&v2.length<=80&&/^[A-Za-z0-9_-]+$/.test(v2))return tag+'['+wa[a2]+'='+__zq+v2+__zq+']';}"
                + "return tag;}\n"
                + "function __zsel(el){try{if(!el||!el.tagName)return '';var path=[],loose=[],cur=el;"
                + "while(cur&&cur.nodeType===1&&cur!==document.documentElement&&path.length<7){"
                + "var seg=__zseg(cur),par=cur.parentElement,segL=seg;"
                + "if(par){var idx=0,total=0;for(var k=0;k<par.children.length;k++){var sib=par.children[k];"
                + "if(sib.tagName===cur.tagName){total++;if(sib===cur)idx=total;}}"
                + "if(total>1)seg+=':nth-of-type('+idx+')';}"
                + "path.unshift(seg);loose.unshift(segL);var candidate=path.join('>');"
                + "try{if(candidate.length<=380&&document.querySelectorAll(candidate).length===1){"
                + "var lc=loose.join('>');try{if(lc.length<=380&&document.querySelectorAll(lc).length===1)return lc;}catch(x){}"
                + "return candidate;}}catch(x){}"
                + "cur=par;}return path.join('>');}catch(e){return (el&&el.tagName?el.tagName.toLowerCase():'');}}\n"
                + "function __zclean(){try{"
                + "var h=document.getElementById('__boltZhi');if(h)h.remove();"
                + "var b=document.getElementById('__boltZbar');if(b)b.remove();"
                + "if(window.__zapPrev){window.__zapPrev.forEach(function(e){"
                + "e.style.filter=(window.__zapPrevF.get(e))||'';});window.__zapPrev=null;}"
                + "window.__zapHiEl=null;}catch(e){}}\n"
                + "function __zstop(){try{window.__boltZap(false);}catch(e){}}\n"
                + "function __zhi(el,lock){window.__zapHiEl=el;var o=document.getElementById('__boltZhi');"
                + "if(!o){o=document.createElement('div');o.id='__boltZhi';"
                + "o.style.cssText='position:fixed;pointer-events:none;z-index:2147483646;"
                + "border:2px solid #00C853;background:rgba(0,200,83,.14);box-sizing:border-box';"
                + "document.documentElement.appendChild(o);}"
                + "var r=el.getBoundingClientRect();o.style.left=r.left+'px';o.style.top=r.top+'px';"
                + "o.style.width=r.width+'px';o.style.height=r.height+'px';"
                + "o.style.borderColor=lock?'#00C853':'#FF6D00';"
                + "o.style.background=lock?'rgba(0,200,83,.14)':'rgba(255,109,0,.15)';}\n"
                // v1.4.37-beta97 — the outline follows the selected element on
                // scroll/resize (fixed overlay used to stay at the old spot).
                + "var __zrt=0;function __zsync(){try{if(!window.__zapOn||!window.__zapHiEl)return;"
                + "if(__zrt)return;__zrt=setTimeout(function(){__zrt=0;try{"
                + "if(window.__zapOn&&window.__zapHiEl)__zhi(window.__zapHiEl,true);"
                + "}catch(e){}},60);}catch(e){}}\n"
                + "try{window.addEventListener('scroll',__zsync,true);"
                + "window.addEventListener('resize',__zsync);}catch(e){}\n"
                + "function __zcount(el){try{return document.querySelectorAll(__zsel(el)).length;}catch(e){return 0;}}\n"
                + "function __zbar(el){var b=document.getElementById('__boltZbar');"
                + "if(b)b.remove();b=document.createElement('div');b.id='__boltZbar';"
                + "b.style.cssText='position:fixed;left:50%;transform:translateX(-50%);bottom:18px;"
                + "max-width:calc(100vw - 12px);box-sizing:border-box;flex-wrap:wrap;justify-content:center;"
                + "z-index:2147483647;display:flex;gap:6px;padding:6px;border-radius:14px;"
                + "background:rgba(16,18,20,.96);font:13px sans-serif;color:#fff;"
                + "box-shadow:0 4px 18px rgba(0,0,0,.4)';"
                + "var mk=function(t,fn,acc){var btn=document.createElement('div');btn.textContent=t;"
                + "btn.style.cssText='padding:9px 14px;border-radius:9px;white-space:nowrap;cursor:pointer;'+(acc"
                + "?'background:#00A94F;color:#fff;':'background:#3a3d40;color:#ddd;');"
                + "btn.addEventListener('click',function(ev){ev.preventDefault();ev.stopPropagation();fn();});"
                + "b.appendChild(btn);};"
                + "var upd=function(){try{var n=__zcount(window.__zapEl);"
                + "__zhi(window.__zapEl,true);__zbarLabel(b,n);}catch(e){}};"
                + "mk('Block',function(){try{var s=__zsel(window.__zapEl);var n=__zcount(window.__zapEl);"
                + "__zstop();Bolt.zapPick(s,String(n));}catch(e){}},true);"
                + "mk('Wider',function(){try{if(window.__zapEl&&window.__zapEl.parentElement"
                + "&&window.__zapEl.parentElement!==document.body"
                + "&&window.__zapEl.parentElement!==document.documentElement){"
                + "__zprevOff();window.__zapEl=window.__zapEl.parentElement;upd();}}catch(e){}});"
                + "mk('Preview',function(){try{if(window.__zapPrev){__zprevOff();return;}"
                + "var s=__zsel(window.__zapEl);var es=document.querySelectorAll(s);"
                + "window.__zapPrevF=new Map();window.__zapPrev=es;"
                + "for(var i=0;i<es.length;i++){window.__zapPrevF.set(es[i],es[i].style.filter||'');"
                + "es[i].style.filter='grayscale(1) opacity(.35)';}}catch(e){}});"
                + "mk('Cancel',function(){__zstop();},false);"
                + "document.documentElement.appendChild(b);__zbarLabel(b,__zcount(window.__zapEl));return b;}\n"
                + "function __zbarLabel(b,n){try{var l=document.getElementById('__boltZcnt');"
                + "if(!l){l=document.createElement('div');l.id='__boltZcnt';"
                + "l.style.cssText='padding:9px 8px;color:#bbb';b.insertBefore(l,b.firstChild);}"
                + "l.textContent=n+' match'+(n===1?'':'es');}catch(e){}}\n"
                + "function __zprevOff(){try{if(window.__zapPrev){window.__zapPrev.forEach(function(e){"
                + "e.style.filter=(window.__zapPrevF.get(e))||'';});window.__zapPrev=null;}}catch(e){}}\n"
                + "function __zc(e){try{if(!window.__zapOn||__zui(e.target))return;"
                + "var el=e.target;if(!el||!el.tagName||el===document.documentElement||el===document.body)return;"
                + "e.preventDefault();e.stopPropagation();if(e.stopImmediatePropagation)e.stopImmediatePropagation();"
                + "window.__zapEl=el;__zprevOff();__zhi(el,true);__zbar(el);"
                + "}catch(x){}}\n"
                // ---- text extraction for TTS ----
                + "window.__boltText=function(){try{return (document.body?document.body.innerText:'').slice(0,30000);}catch(e){return '';}};\n"
                // ---- v1.3.31 OTP field detection (built-in authenticator) ----
                // Focusing a 2FA input (autocomplete=one-time-code, 6/8-digit
                // numeric input, name/id naming otp/totp/code/verification)
                // tells Java (Bolt.otpField(true)), which offers the matching
                // authenticator code as a fill chip; __boltFillOtp(code) is
                // what the chip's tap calls back into.
                + "function __boltOtpEl(el){try{if(!el||el.tagName!=='INPUT')return false;"
                + "var ac=(el.getAttribute('autocomplete')||'').toLowerCase();if(ac==='one-time-code')return true;"
                + "var im=(el.getAttribute('inputmode')||'').toLowerCase();var ml=parseInt(el.getAttribute('maxlength')||'0',10)||0;"
                + "var nm=((el.name||'')+' '+(el.id||'')+' '+(el.type||'')+' '+(el.className||'')).toLowerCase();"
                + "if(/otp|totp|2fa|twofa|one[- ]?time|verification|verify|authenticat|security[- ]?code|confirm[- ]?code/.test(nm))return true;"
                + "if((im==='numeric'||el.type==='tel'||el.type==='number')&&ml>=4&&ml<=8)return true;"
                + "if(el.type==='text'&&ml>=6&&ml<=8&&/code|pin|token/.test(nm))return true;"
                + "return false;}catch(e){return false;}}\n"
                + "var __boltOtpArmed=false;"
                + "document.addEventListener('focusin',function(ev){try{var el=ev.target;"
                + "var is=__boltOtpEl(el);"
                + "if(is&&!__boltOtpArmed){__boltOtpArmed=true;window.__boltOtpField=el;"
                + "try{Bolt.otpField(true);}catch(x){}}"
                + "else if(!is&&__boltOtpArmed){__boltOtpArmed=false;window.__boltOtpField=null;"
                + "try{Bolt.otpField(false);}catch(x){}}}catch(e){}},true);\n"
                + "window.__boltFillOtp=function(code){try{var el=window.__boltOtpField;"
                + "if(!el){var ins=document.querySelectorAll('input');for(var i=0;i<ins.length;i++){if(__boltOtpEl(ins[i])&&!ins[i].value){el=ins[i];break;}}}"
                + "if(!el)return false;el.value=String(code);"
                + "el.dispatchEvent(new Event('input',{bubbles:true}));el.dispatchEvent(new Event('change',{bubbles:true}));"
                + "return true;}catch(e){return false;}};\n"
                // ---- v1.3.38 password vault detection ----
                // A login form SUBMIT (a form carrying a password field with a
                // value) reports host/user/pass to Java (Bolt.pwSubmit → the
                // save offer; Java decides whether to show it and NEVER
                // stores anything without the user's tap on Save). Focusing a
                // password field asks the vault for a fill chip
                // (Bolt.pwField), and __boltFillPw(user,pass) is what the
                // chip's tap calls back into — username + password, with
                // input/change events so modern frameworks notice.
                + "function __boltUserField(f){try{if(!f||!f.querySelectorAll)return null;"
                + "var ins=f.querySelectorAll('input');for(var i=0;i<ins.length;i++){var el=ins[i];"
                + "var ty=(el.type||'').toLowerCase();"
                + "if(ty==='password'||ty==='hidden'||ty==='submit'||ty==='button'||ty==='checkbox'||ty==='radio')continue;"
                + "var ac=(el.getAttribute('autocomplete')||'').toLowerCase();"
                + "if(ac.indexOf('username')>=0||ty==='email'||ty==='text'||ty==='tel')return el;}"
                + "return null;}catch(e){return null;}}\n"
                + "function __boltPwReport(f){try{if(!f)return false;"
                + "var pw=f.querySelector?f.querySelector('input[type=password]'):null;"
                + "if(!pw||!pw.value)return false;var us=f.querySelector?__boltUserField(f):null;"
                + "var u=us&&us.value?us.value:'';"
                // v1.4.4 — THE REMEMBERED USERNAME (the multi-account corpse
                // half): two-step sign-ins ask the username on screen 1 and
                // show the password alone on screen 2 — the submit report
                // carried u='' both times, so every account on such a site
                // saved into ONE (host,'') row and the second account
                // OVERWROTE the first ("unable to save multiple passwords
                // for multiple accounts on the same site"). The LAST
                // username-ish field the page focused is remembered
                // (__boltLastUserEl, set by the focusin detector below) and
                // fills the gap — screen 2's report carries screen 1's
                // username, each account lands in its OWN (host,user) row.
                + "if(!u){var lu=window.__boltLastUserEl;if(lu&&lu.value){u=lu.value;}}"
                + "var k=u+'\u0001'+pw.value;"
                + "if(window.__boltPwSent===k)return false;window.__boltPwSent=k;"
                + "try{Bolt.pwSubmit(location.host,u,pw.value);}catch(x){}return true;}"
                + "catch(e){return false;}}\n"
                // v1.3.39 FIELD FIX + v1.3.40 WIDENING ("I still don't get
                // prompted to save on logins — I get the google prompt only,
                // not the bolt prompt"): SPA sign-ins (Google et al.) never
                // fire a native submit, AND Google's "Next" button is
                // FORM-LESS — the v1.3.39 click-capture bailed at
                // el.closest('form') == null, which is exactly why the
                // prompt never fired there. Now: submit-ish clicks fall back
                // to a DOCUMENT scan for a filled password field; the ENTER
                // key reports from the password field itself (the earliest,
                // never-cleared moment); visibilitychange is the background
                // last-chance alongside pagehide.
                + "document.addEventListener('submit',function(ev){try{__boltPwReport(ev.target);}"
                + "catch(e){}},true);\n"
                + "document.addEventListener('click',function(ev){try{var el=ev.target;"
                + "if(!el||!el.closest)return;"
                + "var isSub=(el.tagName==='INPUT'&&(el.type||'').toLowerCase()==='submit');"
                + "if(!isSub&&el.tagName==='BUTTON'){var tx=(el.textContent||el.value||'');"
                + "isSub=/sign|log|next|continue|submit|verify|create|register|go|enter|access/i.test(tx);}"
                + "if(!isSub)return;"
                + "var f=el.closest('form');"
                + "var pw=f?f.querySelector('input[type=password]'):null;"
                + "if(!pw||!pw.value){var pws=document.querySelectorAll('input[type=password]');"
                + "for(var i=0;i<pws.length;i++){if(pws[i].value){pw=pws[i];f=pw.form||null;break;}}}"
                + "if(!pw||!pw.value)return;"
                + "__boltPwReport(f||document);}catch(e){}},true);\n"
                + "document.addEventListener('keydown',function(ev){try{"
                + "if(ev.keyCode!==13&&ev.key!=='Enter')return;"
                + "var el=ev.target;if(!el||el.tagName!=='INPUT')return;"
                + "var ty=(el.type||'').toLowerCase();"
                + "if(ty!=='password'&&ty!=='text'&&ty!=='email'&&ty!=='tel')return;"
                + "var pw=null;var f=el.form||null;"
                + "if(f){pw=f.querySelector('input[type=password]');}"
                + "if(!pw&&ty==='password')pw=el;"
                + "if(!pw){var pws=document.querySelectorAll('input[type=password]');"
                + "for(var i=0;i<pws.length;i++){if(pws[i].value){pw=pws[i];f=pw.form||null;break;}}}"
                + "if(!pw||!pw.value)return;"
                + "__boltPwReport(f||document);}catch(e){}},true);\n"
                + "window.addEventListener('pagehide',function(){try{var pws="
                + "document.querySelectorAll('input[type=password]');"
                + "for(var i=0;i<pws.length;i++){if(pws[i].value){"
                + "__boltPwReport(pws[i].form?pws[i].form:document);break;}}}catch(e){}});\n"
                + "document.addEventListener('visibilitychange',function(){try{"
                + "if(document.visibilityState!=='hidden')return;var pws="
                + "document.querySelectorAll('input[type=password]');"
                + "for(var i=0;i<pws.length;i++){if(pws[i].value){"
                + "__boltPwReport(pws[i].form?pws[i].form:document);break;}}}catch(e){}});\n"
                // v1.3.39 hardening — three more login paths the nets above
                // can miss: (a) ENTER pressed in the password field (no
                // click, no submit on some SPAs), (b) scripted
                // form.submit() (no submit EVENT fires — the method is
                // called directly), (c) SPA route changes after sign-in
                // (pushState/replaceState/popstate — no pagehide ever
                // comes). All funnel through the same once-per-(user,pass)
                // reporter.
                + "document.addEventListener('keydown',function(ev){try{"
                + "var el=ev.target;"
                + "if(ev.key==='Enter'&&el&&el.tagName==='INPUT'"
                + "&&(el.type||'').toLowerCase()==='password'){"
                + "var f=el.form?el.form:(el.closest?el.closest('form'):null);"
                + "__boltPwReport(f||document);}}catch(e){}},true);\n"
                + "try{if(HTMLFormElement&&HTMLFormElement.prototype"
                + "&&!HTMLFormElement.prototype.__boltPatched){"
                + "var __boltFs=HTMLFormElement.prototype.submit;"
                + "HTMLFormElement.prototype.submit=function(){try{__boltPwReport(this);}catch(e){}"
                + "return __boltFs.apply(this,arguments);};"
                + "HTMLFormElement.prototype.__boltPatched=true;}}catch(e){}\n"
                + "try{var __boltPs=history.pushState;"
                + "history.pushState=function(){try{__boltPwReport(document);}catch(e){}"
                + "return __boltPs.apply(this,arguments);};"
                + "var __boltRs=history.replaceState;"
                + "history.replaceState=function(){try{__boltPwReport(document);}catch(e){}"
                + "return __boltRs.apply(this,arguments);};"
                + "window.addEventListener('popstate',function(){try{__boltPwReport(document);}catch(e){}},true);}catch(e){}\n"
                + "var __boltPwArmed=false;"
                // v1.3.79 — USERNAME-FIRST FLOWS: many sites ask for the
                // username on screen 1 and only reveal the password field
                // on screen 2 (Google, most banks). The chip used to arm
                // ONLY on a password field, so on exactly those sites
                // "the bolt pop up to fill in the info does not appear"
                // while Google's system prompt did. A login field is now
                // a password field OR a username-ish one (autocomplete
                // username, or text/email/tel inside a form — or document —
                // that carries a password field).
                + "function __boltLoginField(el){try{if(!el||el.tagName!=='INPUT')return false;"
                + "var ty=(el.type||'').toLowerCase();"
                + "if(ty==='password')return true;"
                + "if(ty!=='text'&&ty!=='email'&&ty!=='tel')return false;"
                + "var ac=(el.getAttribute('autocomplete')||'').toLowerCase();"
                + "if(ac.indexOf('username')>=0)return true;"
                + "var f=el.form?el.form:(el.closest?el.closest('form'):null);"
                + "var root=(f&&f.querySelectorAll)?f:document;"
                + "if(root.querySelector&&root.querySelector('input[type=password]'))return true;"
                + "return false;}catch(e){return false;}}\n"
                + "document.addEventListener('focusin',function(ev){try{var el=ev.target;"
                + "var is=__boltLoginField(el);"
                // v1.3.91 — THE PAGE HOST RIDES THE EVENT (the v1.3.79
                // favicon law: the PAGE is the one source of truth for
                // where it is — an embedded/SSO login form can live on a
                // different origin than the tab URL, and the fill chip's
                // vault lookup keyed on the tab host found nothing =
                // "I don't get bolt's prompt to fill my saved passwords").
                + "if(is&&!__boltPwArmed){__boltPwArmed=true;window.__boltPwFocused=el;"
                // v1.4.4 — remember the LAST username-ish field (the pw
                // submit's fallback for two-step sign-ins, see
                // __boltPwReport): screen 2's password-only form inherits
                // screen 1's username.
                + "if(el.type!=='password'){window.__boltLastUserEl=el;}"
                + "try{Bolt.pwField(location.host,true);}catch(x){}}"
                + "else if(!is&&__boltPwArmed){__boltPwArmed=false;window.__boltPwFocused=null;"
                + "try{Bolt.pwField('',false);}catch(x){}}}catch(e){}},true);\n"
                // v1.4.4 — THE CLICK RE-ARM (the "does not always offer to
                // fill" corpse): the chip retires after 30 s, but a focused
                // field never re-fires focusin — tapping the SAME password
                // box again did nothing and the chip stayed gone. A click on
                // a login field re-asks Java for the chip (showPwChip
                // no-ops while one is alive, re-shows when retired).
                + "document.addEventListener('click',function(ev){try{var el=ev.target;"
                + "if(el&&el.tagName==='INPUT'&&__boltLoginField(el)){"
                + "window.__boltPwFocused=el;"
                + "try{Bolt.pwField(location.host,true);}catch(x){}}}catch(e){}},true);\n"
                // v1.3.79 — THE FIELD RECT: where the focused login/otp/form
                // field sits (CSS-px viewport coords) — the fill chips
                // anchor to THIS, not to the keyboard.
                + "window.__boltFieldRect=function(){try{"
                + "var el=window.__boltPwFocused||window.__boltOtpField||document.activeElement;"
                + "if(!el||!el.getBoundingClientRect)return null;"
                + "var r=el.getBoundingClientRect();"
                + "return {t:Math.round(r.top),b:Math.round(r.bottom)};}catch(e){return null;}};\n"
                // v1.4.25 — THE ROBUST FILL (the silent-guard corpse: the
                // the portal-fixture login lives in a cross-origin SSO iframe
                // (auth1.example.edu) the main frame never reaches — the old
                // guard `__boltFillPw&&…` in the MAIN frame alone found
                // nothing and failed SILENTLY). The fill now rides the
                // NATIVE value setter (React/Vue-controlled inputs notice)
                // with input/change events, the username hunt widens
                // (autocomplete/name/id/mail/phone), and the PER-FRAME
                // FrameHooks relay routes the tap to the frame that
                // actually holds the password field (util/FrameHooks.kt
                // section 5 — __boltFillPwAll); the outcome is reported
                // through Bolt.pwFillResult, never silent.
                + "function __boltSetVal(el,v){try{var d=null;"
                + "try{d=Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype,'value');}catch(x){}"
                + "try{if(d&&d.set){d.set.call(el,v);}else{el.value=v;}}catch(x){try{el.value=v;}catch(y){}}"
                + "try{el.dispatchEvent(new Event('input',{bubbles:true}));}catch(x){}"
                + "try{el.dispatchEvent(new Event('change',{bubbles:true}));}catch(x){}}catch(e){}}\n"
                + "window.__boltFillPw=function(u,p){try{var el=null;"
                + "var ins=document.querySelectorAll('input[type=password]');"
                + "if(window.__boltPwFocused)el=window.__boltPwFocused;else if(ins.length)el=ins[0];"
                + "if(!el)return false;"
                + "var ty=(el.type||'').toLowerCase();"
                + "if(ty!=='password'){"
                + "__boltSetVal(el,u);"
                + "if(ins.length){el=ins[0];}else{return true;}}"
                + "var f=el.form?el.form:(el.closest?el.closest('form'):null);"
                + "var us=f?__boltUserField(f):__boltUserField(document);"
                + "if(us&&u&&us!==el){__boltSetVal(us,u);}"
                + "__boltSetVal(el,p);"
                + "return true;}catch(e){return false;}};\n"
                // ---- v1.3.39 PROFILES (menu-3 #13): address/card autofill ----
                // Focusing a form-ish field (autocomplete/name/id heuristics)
                // asks Java for the profile chip; __boltFillProfile(json)
                // writes every matching field with input/change events.
                + "function __boltFormish(el){try{if(!el||el.tagName!=='INPUT')return false;"
                + "var ty=(el.type||'').toLowerCase();"
                + "if(ty==='password'||ty==='hidden'||ty==='button'||ty==='submit'||ty==='radio')return false;"
                + "var ac=(el.getAttribute('autocomplete')||'').toLowerCase();"
                + "var nm=((el.name||'')+' '+(el.id||'')+' '+ac).toLowerCase();"
                + "return /cc-|card|exp|cvc|cvv|address|street|city|postal|zip|country|"
                + "region|province|given-name|family-name|fullname|username|email|tel|phone|"
                + "^(name)$/.test(nm)||ac.indexOf('name')>=0;}catch(e){return false;}}\n"
                + "var __boltFormArmed=false;\n"
                + "document.addEventListener('focusin',function(ev){try{var el=ev.target;"
                + "var is=__boltFormish(el);"
                + "if(is&&!__boltFormArmed){__boltFormArmed=true;"
                + "try{Bolt.formField(true);}catch(x){}}"
                + "else if(!is&&__boltFormArmed){__boltFormArmed=false;"
                + "try{Bolt.formField(false);}catch(x){}}}catch(e){}},true);\n"
                + "window.__boltFillProfile=function(json){try{var d=typeof json==='string'?"
                + "JSON.parse(json):json;var n=0;var ins=document.querySelectorAll('input');"
                + "for(var i=0;i<ins.length;i++){var el=ins[i];"
                + "var ac=(el.getAttribute('autocomplete')||'').toLowerCase();"
                + "var nm=((el.name||'')+' '+(el.id||'')+' '+ac).toLowerCase();"
                + "var key=null;"
                + "if(/cc-number|cardnumber|card-number|cardnum/.test(nm))key='card';"
                + "else if(/cc-exp|expir/.test(nm))key='exp';"
                + "else if(/cc-csc|cvc|cvv|securitycode|cardcode/.test(nm))key='cvv';"
                + "else if(/email/.test(nm))key='email';"
                + "else if(/tel|phone/.test(nm))key='phone';"
                + "else if(/address2|address-line2|street2|apt/.test(nm))key='address2';"
                + "else if(/address|street/.test(nm))key='address';"
                + "else if(/city|town/.test(nm))key='city';"
                + "else if(/postal|zip/.test(nm))key='zip';"
                + "else if(/country|nation/.test(nm))key='country';"
                + "else if(/organi[sz]ation|company/.test(nm))key='org';"
                + "else if(/family-name|lastname|last-name|surname/.test(nm))key=null;"
                + "else if(/given-name|firstname|first-name/.test(nm))key=null;"
                + "else if(/fullname|^name$|(^(name)$)/.test(nm)||ac.indexOf('name')>=0)key='name';"
                + "if(key&&d[key]){el.value=d[key];"
                + "el.dispatchEvent(new Event('input',{bubbles:true}));"
                + "el.dispatchEvent(new Event('change',{bubbles:true}));n++;}}"
                + "return n;}catch(e){return 0;}};\n"
                // ================= boot =================
                + "try{if(spoofOn)applySpoof();}catch(e){}\n"
                + "try{hookEvents();}catch(e){}\n"
                // v1.3.69 — the outer-size spoof installs at boot (armed-
                // guarded getter: inert until PipVideo.pinJs sets
                // window.__boltpip, live-native values while disarmed)
                + "try{pipOuterSpoof();}catch(e){}\n"
                + "try{hookStoppers();}catch(e){}\n"
                + "try{hookRAF();}catch(e){}\n"
                // v1.3.18: player-side metadata swaps (YouTube video change) fire
                // metadatachange on the page MediaSession — instant re-report.
                + "try{if(navigator.mediaSession&&navigator.mediaSession.addEventListener)navigator.mediaSession.addEventListener('metadatachange',function(){report(true);});}catch(e){}\n"
                // v1.3.28 — SPA navigation watcher: an autoplay/queue switch is
                // a history.pushState navigation (no page load; the video
                // element is reused, so play/loadedmetadata alone can race the
                // metadata). YouTube fires its own yt-navigate-finish; every
                // SPA player emits popstate/pushState. Re-report a few times
                // while the player swaps sources and metadata lands.
                + "function spaNav(){try{[400,1200,3000].forEach(function(ms){setTimeout(function(){try{report(true);}catch(x){}},ms);});}catch(x){}}\n"
                + "try{window.addEventListener('popstate',function(){try{spaNav();}catch(x){}},true);\n"
                + "document.addEventListener('yt-navigate-finish',function(){try{spaNav();}catch(x){}},true);}catch(e){}\n"
                + "try{if(window.history&&history.pushState){var __hp=history.pushState,__hr=history.replaceState;\n"
                + "history.pushState=function(){var r=__hp.apply(this,arguments);try{spaNav();}catch(x){}return r;};\n"
                + "history.replaceState=function(){var r=__hr.apply(this,arguments);try{spaNav();}catch(x){}return r;};}}catch(e){}\n"
                // ---- v1.3.61 PSEUDO-FULLSCREEN WATCHER ----
                // The v1.3.60 field report: "the scripts overlay reaches
                // desktop site video full screen, in mobile site script works
                // fine". Mobile pages go through the real Fullscreen API
                // (document.fullscreenElement set, app custom view up, the
                // page's ::backdrop covers body-level overlays) — desktop
                // players sometimes CSS-maximize INSTEAD (their own fallback
                // when the request is rejected or never sent): fullscreenElement
                // stays null, NOTHING tells the browser chrome to leave, and
                // every floating surface (Bolt's bars, quick panel, fill
                // chips — and any userscript panels) rides the "fullscreen"
                // video. This watcher reports the state so Java can sweep its
                // own chrome out of the way (Bolt.pseudo). Deliberately cheap:
                // a no-op early-exit when no media is active, ~1 s cadence,
                // edge-triggered reporting (only on state CHANGES).
                + "var __pfLast=0,__pfAt=0;\n"
                + "function __pfCheck(force){try{\n"
                + "var now=Date.now();if(!force&&now-__pfAt<800)return;__pfAt=now;\n"
                + "var on=0;"
                + "try{if(!document.fullscreenElement&&!document.webkitFullscreenElement){"
                + "var v=playingEl();if(!v&&active&&!active.ended&&!active.paused)v=active;"
                + "if(v&&v.tagName==='VIDEO'&&!v.paused&&!v.ended&&v.videoWidth>0){"
                + "var r=v.getBoundingClientRect();var vw=window.innerWidth||1,vh=window.innerHeight||1;"
                + "if(r.width>=vw*0.95&&r.height>=vh*0.95&&r.left<=vw*0.05&&r.top<=vh*0.05)on=1;}}}catch(x){}\n"
                + "if(on!==__pfLast){__pfLast=on;try{Bolt.mediaEvent('pseudo',String(on));}catch(x){}}}catch(e){}}\n"
                + "try{setInterval(function(){try{"
                + "if(playingSet.size===0&&!(active&&!active.ended))return;__pfCheck(false);}catch(e){}},1000);}catch(e){}\n"
                + "try{window.addEventListener('resize',function(){try{__pfCheck(true);}catch(x){}},true);}catch(e){}\n"
                + "try{document.addEventListener('fullscreenchange',function(){try{setTimeout(function(){__pfCheck(true);},200);}catch(x){}},true);}catch(e){}\n"
                + "try{document.addEventListener('webkitfullscreenchange',function(){try{setTimeout(function(){__pfCheck(true);},200);}catch(x){}},true);}catch(e){}\n"
                // v1.3.61 evidence channel: a REJECTED requestFullscreen is
                // the smoking gun of the "API never fired" failure class —
                // surface it to the diag log so the next field report can
                // tell the classes apart at a glance.
                + "try{document.addEventListener('fullscreenerror',function(){try{Bolt.mediaEvent('fserr','1');}catch(x){}},true);}catch(e){}\n"
                // ---- v1.3.63 DOCUMENT-FULLSCREEN OVERLAY CONCEALMENT ----
                // The v1.3.62 field report decoded the desktop mystery:
                // desktop YouTube fullscreens <html> (documentElement) —
                // every body-level floating overlay (userscript panels at
                // z-index 2147483647, the Tampermonkey convention) is INSIDE
                // the fullscreen element, so the DOM top layer cannot cover
                // it ("the script overlay does make it into the fullscreen
                // still"), and it rides along into the PiP window. Mobile
                // fullscreens the PLAYER -> overlays are OUTSIDE -> covered
                // -> "works". While a DOCUMENT-level fullscreen is active,
                // hide every direct child of body/documentElement whose
                // computed position is fixed|absolute AND whose computed
                // z-index is >= 100000000 (script territory — no sane site
                // UI lives above 1e8; YouTube's own fullscreen UI sits in
                // the hundreds/thousands); restore exactly what was hidden
                // when it ends. window.__boltFsSweep(1|0) lets Java force
                // and clear it (the wedged-enter rescue and the in-PiP
                // custom-view-death path both use the force).
                + "var __fsHidden=[];\n"
                + "function __fsIsDoc(){try{var fe=document.fullscreenElement||document.webkitFullscreenElement;"
                + "return fe===document.documentElement||fe===document.body;}catch(x){return false;}}\n"
                + "function __fsSweep(hide){try{\n"
                + "if(hide){var cand=[];"
                + "try{var b=document.body;if(b&&b.children)for(var i=0;i<b.children.length;i++)cand.push(b.children[i]);}catch(x){}\n"
                + "try{var h=document.documentElement;if(h&&h.children)for(var j=0;j<h.children.length;j++)cand.push(h.children[j]);}catch(x){}\n"
                + "for(var k=0;k<cand.length;k++){var el=cand[k];"
                + "if(!el||!el.tagName)continue;var tg=el.tagName;"
                + "if(tg==='SCRIPT'||tg==='STYLE'||tg==='LINK'||tg==='META'||tg==='NOSCRIPT'||tg==='BASE')continue;"
                + "if(el===document.body||el===document.documentElement)continue;"
                + "if(typeof el.__boltFsPrevVis!=='undefined')continue;"
                + "var cs;try{cs=window.getComputedStyle(el);}catch(x){continue;}"
                + "if(!cs)continue;var ps=cs.position;"
                + "if(ps!=='fixed'&&ps!=='absolute')continue;"
                + "var z=parseInt(cs.zIndex,10);if(!isFinite(z)||z<100000000)continue;"
                + "try{el.__boltFsPrevVis=el.style.visibility;el.style.visibility='hidden';__fsHidden.push(el);}catch(x){}}\n"
                + "}else{for(var m=0;m<__fsHidden.length;m++){try{var e2=__fsHidden[m];"
                + "if(typeof e2.__boltFsPrevVis!=='undefined'){e2.style.visibility=e2.__boltFsPrevVis;delete e2.__boltFsPrevVis;}}catch(x){}}"
                + "__fsHidden=[];}\n"
                + "}catch(x){}}\n"
                + "function __fsSync(){try{__fsSweep(__fsIsDoc());}catch(x){}}\n"
                + "try{document.addEventListener('fullscreenchange',function(){try{__fsSync();"
                + "if(__fsIsDoc()){[400,1200,2500].forEach(function(ms){setTimeout(function(){try{if(__fsIsDoc())__fsSweep(true);}catch(x){}},ms);});}"
                + "}catch(x){}},true);}catch(e){}\n"
                + "try{document.addEventListener('webkitfullscreenchange',function(){try{__fsSync();}catch(x){}},true);}catch(e){}\n"
                + "window.__boltFsSweep=function(on){try{__fsSweep(!!on);}catch(x){}};\n"
                + "scan();report(true);\n"
                + "})();";
    }

    public static String mediaSettingsJson(Prefs p) {
        return mediaSettingsJson(p, p.bgPlay());
    }

    /** v1.4.37-beta4 (P5) — the PER-TAB shape: bgPlay rides the tab's
     *  own site whitelist (the global default is OFF; the whitelist is
     *  the only ON). The page's visibility spoof (SET.bgPlay) arms only
     *  for a whitelisted site. */
    public static String mediaSettingsJson(Prefs p, boolean bgAllowed) {
        // v1.3.79: + skip (THE SILENCE SKIPPER — the video-control FAB's
        // second independent toggle)
        // v1.3.87: + kf/ska/skb/skm — the four hysteresis knobs (skip
        // factor 1-8x relative, start-after ms, stop-before rewind ms,
        // ignore-silences-under ms; Prefs clamps each to its legal range)
        return "{\"vol\":" + p.lastVolume() + ",\"vocal\":" + p.vocalOn()
                + ",\"speed\":" + p.lastSpeed() + ",\"bgPlay\":" + bgAllowed
                + ",\"booster\":" + p.mediaBooster()
                + ",\"skip\":" + p.mediaSkip()
                + ",\"kf\":" + p.skipFactor()
                + ",\"ska\":" + p.skipAttack()
                + ",\"skb\":" + p.skipRelease()
                + ",\"skm\":" + p.skipMinSilence()
                + ",\"noCookies\":false}";
    }

    /** element-hiding CSS (adblock cosmetic + zaps) injected at onPageFinished. */
    public static String cssInject(String css) {
        if (css == null || css.isEmpty()) return "";
        String safe = css.replace("\\", "\\\\").replace("'", "\\'").replace("\n", "\\n");
        return "(function(){try{var s=document.createElement('style');s.textContent='"
                + safe + "';(document.head||document.documentElement).appendChild(s);}catch(e){}})();";
    }

    /** v1.3.80 — IDEMPOTENT CSS injection: one <style> per id. A re-run with
     *  the same id REPLACES its textContent instead of stacking another
     *  element (the adblock cosmetic pass now runs at BOTH commit-visible
     *  and page-finished — replacement, not duplication, is what makes that
     *  safe; the finish pass extends the early css with the dark fallback). */
    public static String cssInjectOnce(String id, String css) {
        if (css == null || css.isEmpty()) return "";
        String safe = css.replace("\\", "\\\\").replace("'", "\\'").replace("\n", "\\n");
        return "(function(){try{var d=document,s=d.getElementById('" + id + "');"
                + "if(!s){s=d.createElement('style');s.id='" + id
                + "';(d.head||d.documentElement).appendChild(s);}"
                + "s.textContent='" + safe + "';}catch(e){}})();";
    }

    // v1.4.37 wip5 (P3) — cosmeticInjectOnce is RETIRED with the doors:
    // the payload rides the DOCUMENT-START registration
    // (util/CosmeticDocStart.buildPayload — the same in-page idempotent
    // guard: the window marker + the style-id replace), and Java never
    // evaluates the payload again.

    /** fallback dark CSS when webDark enabled.
     *  v1.3.87 — THE MEDIA EXCLUSIONS widened (the field report: "it
     *  inverts images which causes problem and makes ugly"): the static
     *  rule now un-inverts embed/object/[role=img] too, and .__boltNI
     *  is the class the background-image scan pins on every element
     *  whose COMPUTED background-image carries a url() — the old
     *  [style*="background-image"] attribute selector only ever saw
     *  INLINE styles, so every photo/icon set through a CSS CLASS came
     *  out negative. (The scan itself is [darkSmartJs]; both
     *  inversions must stay hue-rotate-paired to approximate the
     *  original colors.)
     *  v1.3.92 — THE PARITY CLASS: .__boltDK cancels the global
     *  inversion for a subtree the parity walk ([darkSmartJs]) proved
     *  already paints DARK — an already-dark component keeps its exact
     *  signature tones instead of being blindly flipped (the v1.3.91
     *  report: "it makes some darker coloured elements (like dark grey)
     *  bright (to light grey) by blind inversion. Also it ends up making
     *  some white elements become black on black hiding buttons"). The
     *  cancel carries contrast(1.111) so the html-level contrast(0.9)
     *  composes back to EXACTLY the original colors (contrast is affine
     *  around the 0.5 pivot — the two applications multiply).
     *  v1.3.93 — THE MEDIA-IN-DK RULE (the bug-hunt pass): an img/video/
     *  .__boltNI inside a preserved dark subtree stacked THREE inversions
     *  (html global + the DK cancel + the media un-invert) = an ODD
     *  count — photos and class-set backgrounds inside dark cards came
     *  out as X-RAY NEGATIVES. Inside .__boltDK the ancestor pair
     *  already cancels to identity, so the media rule must contribute
     *  NOTHING: filter:none (the descendant selectors out-specify the
     *  element/class rules they override). */
    public static String darkFallbackCss() {
        // v1.3.94 — THE CLARITY PASS (the field report: "Also ensure to keep
        // contrast high and thicken up thin elements a bit to increase
        // clarity"): the html contrast raised 0.9 → 1.05 (mid-greys stop
        // washing out against dark grounds; photos/media ride their own
        // un-inverted filter and only meet the mild raster contrast) and a
        // hairline currentColor halo thickens every glyph (thin fonts and
        // hairline UI read clearly on dark; NOT !important so any site-set
        // text-shadow still wins). The DK compensation is the exact
        // inverse: 1/1.05 = 0.9524 (the two compose to identity — contrast
        // is affine around the 0.5 pivot and the applications multiply).
        // v1.4.37-beta28 (P4) - THE EXACT-COUNTER LAW (the field report:
        // "the profile picture in google search still has weird colour in
        // dark mode"). THE CORPSE: the root filter is F = invert(1)
        // hue-rotate(180deg) contrast(0.9) (applied in that order), and
        // the media counter was C = invert(1) hue-rotate(180deg) - the
        // composition F(C(p)) is NOT identity: invert and hue-rotate do
        // not commute (a residue hue shift on saturated colors) and the
        // 1.05 contrast rides unprotected photos. A colorful avatar
        // under that pair reads exactly as weird colour. THE LAW: every
        // counter carries the EXACT inverse of F as a CSS list -
        // F^-1 = contrast(1.1111) hue-rotate(-180deg) invert(1)
        // (contrast first, negative hue, plain invert last: the list
        // applies in order and the composition F.F^-1 = identity EXACTLY
        // - contrast is affine around the 0.5 pivot so 1.05 x 0.9524 = 1,
        // the hue rotations cancel as matrices, invert squared is the
        // identity). The media-under-two-counters restore (__boltMC)
        // becomes F itself (root F x counter F^-1 x counter F^-1 x
        // MC-F = identity), and the input island's un-invert is F^-1
        // too - the field's own paints finally land at their face value.
        // v1.4.37-beta29 (P3) — THE URL-SHAPE SELECTOR LAW (the field
        //  report: "occasional problem in inversion of font colours — the
        //  black texts stay black on the dark inverted background").
        //  THE CORPSE, first half: the attribute selector matched ANY
        //  inline style carrying the SUBSTRING background-image — including
        //  background-image:none — so an element merely RESETTING a
        //  background still got the counter filter F^-1: its whole subtree
        //  (text included) painted at FACE VALUE, black text on the inverted
        //  dark page. THE LAW: the selector now matches the url() shapes
        //  only (background-image:url( and the spaced variant) — a real
        //  inline image gets the first-paint counter, a none/gradient
        //  reset rides the page inversion like content. The NI pin (the
        //  computed-background walk below) is the steady-state owner and
        //  already speaks url() only — this closes the first-paint gap the
        //  same way.
        // v1.4.37-beta59 — THE GREY-DEPTH ROUND (the brain's beta59 brief,
        // MAINTAINER 33a7754; the owner's 12-21 15:11 beta58 log: "see if
        // you can fix ... the via like dark mode and the light shadow" —
        // the Via ask: surfaces dark-GREY with DEPTH, not pure black).
        // THE OLD: contrast(1.05) EXPANDED the post-invert range — white
        // -> #000 pure black (flat, the elevation steps crushed together)
        // and every dark site box-shadow (near-black alpha) inverted into
        // a WHITE glow (the Play Store masks). THE LAW: k=0.9 COMPRESSES
        // the range around the 0.5 pivot: white surfaces -> #0D
        // dark-GREY, the near-white steps survive as an elevation LADDER
        // (#F5 -> #16, #E8 -> #21 — the depth the eye reads), black text
        // -> #F2 light-grey. EVERY F site (the root, the MC restores, the
        // manual + directives) and every F^-1 counter (the media/DK/IF/
        // fullscreen family, darkFixCss, the CFLIP signature the walk's
        // filter guard compares against) flips TOGETHER: F = invert(1)
        // hue-rotate(180deg) contrast(0.9), F^-1 = contrast(1.1111)
        // hue-rotate(-180deg) invert(1) — the composition 0.9 x 1.1111
        // = 1 (the exact-counter law holds; the 4-dp rounding class is
        // the standing 0.9524 precedent). The older comments in this file
        // that narrate 1.05/0.9524 are their rounds' HISTORY (the laws
        // they name stand; the values moved); the beta49 pink-class
        // numbers further below were verified under the old k — the
        // residue class stands (k != 1 either way). The owner's eye tunes
        // k from here (0.85 pushes white -> #13).
        // v1.4.37-beta60 — THE GREY FLOOR (the brain's beta60 brief,
        // MAINTAINER 5cff0f8; the owner's 12-21 16:43 beta59 log: the
        // forced-dark sites "still don't show any signs of grey to
        // separate places or give a depth perception" — the k=0.9 floor
        // (#0D) reads BLACK to the eye, the ladder steps too subtle).
        // THE LAW: k=0.8 — white -> #1A (a floor the eye READS as grey),
        // #F5 -> #22, #E8 -> #2C (the elevation ladder), black -> #E6;
        // the counter flips WITH it: 1.25 — and this time the
        // composition is EXACT (0.8 x 1.25 = 1.0000; 1.25 = 1/0.8 with
        // no rounding class). Every F site and every F^-1 counter below
        // (root/MC/manual+directives vs media/DK/IF/fullscreen/darkFix/
        // CFLIP) flipped TOGETHER per the exact-counter law. The owner's
        // eye tunes k from here (0.75 pushes white -> #20).
        return "html{filter:invert(1) hue-rotate(180deg) contrast(0.8)!important;}"
                + "img,video,picture,canvas,svg,iframe,embed,object,[role=\"img\"],"
                + "[style*=\"background-image:url(\"],[style*=\"background-image: url(\"],.__boltNI"
                + "{filter:contrast(1.25) hue-rotate(-180deg) invert(1)!important;}"
                + ".__boltDK{filter:contrast(1.25) hue-rotate(-180deg) invert(1)!important;}"
                + ".__boltDK img,.__boltDK video,.__boltDK picture,.__boltDK canvas,"
                + ".__boltDK svg,.__boltDK iframe,.__boltDK embed,.__boltDK object,"
                + ".__boltDK [role=\"img\"],.__boltDK [style*=\"background-image:url(\"],"
                + ".__boltDK [style*=\"background-image: url(\"],"
                + ".__boltDK .__boltNI{filter:none!important;}"
                // v1.4.20 — THE UI-ICON RULE: the walk classes small svgs
                // (<= 64 px — hamburger menus, chevrons, tool glyphs) with
                // .__boltIC and this rule takes their OWN un-invert filter
                // away, so they ride the page-level inversion like text: a
                // dark glyph flips to light and reappears on the black
                // ground (the faint-hamburger field report). Class beats the
                // type selector above; inside .__boltDK the DK svg rule and
                // this one agree on filter:none either way.
                // v1.4.21 — the class now covers small IMGs in UI context
                // (menu.png inside buttons/headers — media-family members
                // that were double-un-inverted and stayed black) and small
                // background-image icons on interactive elements (pinned by
                // pinEl/both). One class, one meaning: filter:none = this
                // element rides the page inversion.
                + ".__boltIC{filter:none!important;}"
                // v1.4.37-beta52 (FIX 3) — THE CRISP ROLLBACK: the
                //  beta51 crisp CSS rule RETIRES (the whole __boltCR arm —
                //  image-rendering + will-change:filter + translateZ(0)).
                //  The owner DROPPED the blur ask after the beta51 A/B:
                //  no crisp gain by the eye, and the forced composited
                //  layers cost memory on the 3GB RMX2020 at ~100 tabs.
                //  The counter-filter F^-1 stays (architectural); the
                //  preserved-SVG softness is accepted as-is.
                // v1.4.27 — THE NESTED-MEDIA EXEMPTION (the TBS picture
                // corpse): the counter-invert above applies to img, video,
                // picture, canvas and svg TOGETHER, so media INSIDE an
                // already-counter-inverted <picture> stacks html x picture
                // x img = 3 inversions = ODD = net INVERTED (a standalone
                // img is html x img = 2 = original). The saved TBS DOM
                // carried 65 <picture class=ratio ratio__16x9> blocks each
                // wrapping a ratio__16x9 lazyloaded img with NO __bolt
                // class — every thumbnail read as an x-ray negative. The
                // exemption makes media inside a <picture> contribute NO
                // second counter-filter: picture>img = html x picture = 2
                // = ORIGINAL. The descendant selector out-specifies the
                // type rule it overrides; .__boltIC and the DK descendants
                // agree on filter:none either way; the the portal-fixture site has no
                // <picture> at all (the fixture walk proves the
                // isolation). CSS-only BY DESIGN — the classifier never
                // changes on this round.
                + "picture img,picture video,picture canvas,picture svg"
                + "{filter:none!important;}"
                // v1.4.37-beta26 (P2) — THE COUNTER-RESTORE RULE (the
                // fourth odd-count shape, the media-under-two-counters
                // corpse): the exemptions above (.__boltNI img / .__boltDK
                // img / picture img) all assume EXACTLY ONE counter above
                // the media — html x one counter = even, media exempt =
                // original pixels. But a LIGHT element inside a counter
                // subtree gets DK from the parity walk (the white tile on
                // a photo card: the walk re-inverts it so it reads dark),
                // and media under THAT chain (html x NI x DK) counted
                // THREE — the exemption zeroed the media's own counter
                // and the photo read as an x-ray negative. THE WALK now
                // pins .__boltMC on a media leaf whose ancestor chain
                // carries TWO counters (its incoming parity is odd):
                // the class RESTORES the media counter (html x NI x DK x
                // MC = 4 = even = original pixels). The selector ladder
                // here out-specifies every exemption above (the
                // under-counter pair is 0-2-0, the tagged element pair
                // 0-1-1 later in the sheet — both !important).
                // v1.4.37-beta28 (P4) - the exact-counter algebra: under
                // TWO counters (root F x NI F^-1 x DK F^-1) the media
                // needs F itself to come back to identity (the old list
                // left the same non-commutative residue the base pair did)
                + ".__boltNI .__boltMC,.__boltDK .__boltMC,"
                // v1.4.37-beta44 (FIX B) — the INLINE flavors join the
                // under-counter MC rule (the dhakatribune thumbnail
                // corpse's CSS half): the MC the walk pins on a media
                // leaf under an inline-style counter must out-specify the
                // odd-count exemptions below (a tie at 0,1,1 loses to the
                // LATER rule — the exemption — and the restore never
                // lands). The attribute variants ride the same 0,2,0
                // rung as the class ones.
                + "[style*=\"background-image:url(\"] .__boltMC,"
                + "[style*=\"background-image: url(\"] .__boltMC"
                + "{filter:invert(1) hue-rotate(180deg) contrast(0.8)!important;}"
                + "img.__boltMC,video.__boltMC,picture.__boltMC,canvas.__boltMC,"
                + "svg.__boltMC,iframe.__boltMC,embed.__boltMC,object.__boltMC"
                + "{filter:invert(1) hue-rotate(180deg) contrast(0.8)!important;}"
                // v1.4.37-beta24 (P2) — THE ODD-COUNT IMAGE LAW (the field
                // report: "does not invert any kind of images like content,
                // logo or profile pictures in websites like fb, yt or
                // thumbnails like in the daily star"): an img/video/svg
                // inside a COUNTER-INVERTED container (a .__boltNI
                // background-image card, an inline [style*=background-image]
                // wrapper) stacked THREE inversions (html global + the
                // container counter + the media's own counter) = an ODD
                // count — the photo came out as an x-ray negative. The
                // v1.4.27 picture>img law, GENERALIZED: media inside a
                // counter-inverted container contributes NO second
                // counter (html x container = 2 = the original pixels;
                // inside .__boltDK the existing rules agree on
                // filter:none either way).
                + ".__boltNI img,.__boltNI video,.__boltNI picture,.__boltNI canvas,"
                + ".__boltNI svg,[style*=\"background-image:url(\"] img,"
                + "[style*=\"background-image: url(\"] img,"
                + "[style*=\"background-image:url(\"] video,"
                + "[style*=\"background-image: url(\"] video,"
                + "[style*=\"background-image:url(\"] picture,"
                + "[style*=\"background-image: url(\"] picture,"
                + "[style*=\"background-image:url(\"] canvas,"
                + "[style*=\"background-image: url(\"] canvas,"
                + "[style*=\"background-image:url(\"] svg,"
                + "[style*=\"background-image: url(\"] svg"
                + "{filter:none!important;}"
                // v1.4.37-beta20 (P4) — THE INPUT ISLAND LAW (the field
                // report: "sometimes [dark mode] does not apply properly,
                // makes black text on black background while typing the
                // texts in prompt boxes"). THE CORPSE: the html-level
                // inversion inverts painted pixels, but the TYPING layers —
                // the caret, IME composition spans, the autofill overlay —
                // ride the element's COMPUTED colors and can paint
                // UNFILTERED on the visually-dark field: dark computed
                // color = black on black while typing, invisible text.
                // v1.4.37-beta23 (P1) — the dark-island repair forced the
                // STANDARD DARK PAIR (#202124 ground + white text).
                // v1.4.37-beta24 (P2) — THE SMART ISLAND (the maintainer's
                // verdict on the forced pair: "I don't want any extra
                // artificial background at all. I want the dark mode to
                // smartly adjust everything like when background is
                // white, shift to black text and white text for blackish
                // background"). THE LAW NOW — NO FORCED GROUND EVER: the
                // counter-invert stays (it cancels the html inversion so
                // the field's own paints land at their FACE VALUE — the
                // site's own light field shows light, a dark-themed field
                // shows dark) and the typing-layer pair is chosen BY THE
                // FIELD'S OWN EFFECTIVE GROUND LUMINANCE: a LIGHT ground
                // gets dark text (#202124, placeholder #5f6368); a DARK
                // ground gets white text (placeholder #9aa0a6). The island
                // walker (inputFix, [darkSmartJs]) measures the field's
                // computed background (walking up through transparent
                // ancestors — a transparent field rides the INVERTED
                // ancestor ground) and pins the pair class: __boltL on a
                // light ground, __boltD on a dark one. The
                // original invisible-typing corpse stays dead (the computed
                // color always contrasts its own effective ground) AND no
                // artificial rectangle ever paints.
                + ".__boltIF{filter:contrast(1.25) hue-rotate(-180deg) invert(1)!important;}"
                + ".__boltIF.__boltL{color:#202124!important;caret-color:#202124!important;"
                + "-webkit-text-fill-color:#202124!important;}"
                + ".__boltIF.__boltL::placeholder{color:#5f6368!important;"
                + "-webkit-text-fill-color:#5f6368!important;}"
                + ".__boltIF.__boltL:-webkit-autofill{-webkit-box-shadow:0 0 0 1000px #ffffff"
                + " inset!important;-webkit-text-fill-color:#202124!important;"
                + "transition:background-color 9999s ease-out!important;}"
                + ".__boltIF.__boltD{color:#ffffff!important;caret-color:#ffffff!important;"
                + "-webkit-text-fill-color:#ffffff!important;}"
                + ".__boltIF.__boltD::placeholder{color:#9aa0a6!important;"
                + "-webkit-text-fill-color:#9aa0a6!important;}"
                + ".__boltIF.__boltD:-webkit-autofill{-webkit-box-shadow:0 0 0 1000px #303134"
                + " inset!important;-webkit-text-fill-color:#ffffff!important;"
                + "transition:background-color 9999s ease-out!important;}"
                + "html body *:not(img):not(video):not(picture):not(canvas)"
                + ":not(svg):not(iframe):not(embed):not(object)"
                + "{text-shadow:0 0 0.35px currentColor;}"
                // v1.4.37-beta60 — THE SHADOW RETIREMENT (the brain's
                // beta60 brief; the owner's 12-21 16:43 beta59 log: "many
                // sites have an aggressive white border issue around many
                // elements in dark mode now" — the NEW beta59
                // regression). THE CORPSE: the beta59 damping blanket
                // painted a WHITE 0.24-alpha shadow on EVERY element — on
                // dark-pre-invert surfaces (buttons/badges/dark headers
                // on light sites) the white blend LIGHTENS the edge strip
                // pre-invert, and post-invert that strip is a LIGHT RING
                // on the dark ground = the aggressive white border. THE
                // LAW: box-shadow:NONE on the SAME family — the site
                // shadow is REMOVED, not re-tinted: the depth SYSTEM is
                // the grey ladder above (k=0.8: the #1A floor + the
                // #22/#2C steps), a bolt-added shadow adds NOTHING the
                // ladder does not already carry (the Via model: depth
                // from the ladder, never from added shadows). The element
                // list mirrors the old damping family (media excluded —
                // the counters own those). !important beats the site's
                // own shadows; the two :not(#__) bumpers keep the (0,2,
                // 0,11) class so it also beats a single-class !important
                // shadow; the autofill -webkit-box-shadow inset fills are
                // a DIFFERENT property lane and keep their own
                // higher-class rules; the true-color clones escape the
                // root filter, so the TC subtree's exemption rule below
                // keeps any blanket off an unfiltered clone.
                + "html body *:not(#__):not(#__):not(img):not(video)"
                + ":not(picture):not(canvas):not(svg):not(iframe)"
                + ":not(embed):not(object)"
                + "{box-shadow:none!important;}"
                + ".__boltTC *:not(#__):not(#__){box-shadow:none!important;}"
                // v1.4.37-beta48 (FIX 2) — THE FULLSCREEN-VIDEO TRUE-COLOR
                // LAW (the brain's brief; the 12-18 field log's corpse:
                // the fs show -> fs enter -> fs fsel=1 chain on
                // m.youtube.com while the page carried Bolt's root
                // inversion — the fullscreen video played INVERTED, the
                // exact-counter the media family pins on inline video
                // never reaching the fullscreen top layer). THE LAW: the
                // sheet pins the EXACT counter on the fullscreen family
                // itself — video:fullscreen and :fullscreen and
                // ::backdrop each carry F^-1 so any video riding the
                // root inversion through the top layer shows TRUE
                // COLORS (a re-parented/new player element covered — the
                // pseudo-classes match whatever the engine lifted into
                // the top layer, never a class the walk had to pin), and
                // the MEDIA INSIDE :Fullscreen goes filter:none — the
                // fullscreen element already carries its own F^-1, so a
                // nested media's own counter would stack to the odd
                // count (html F x fs F^-1 x media F^-1 = INVERTED — the
                // double-counter corpse the MC family already knows). The
                // fs DOOR (BrowserActivity.onShowCustomView) strips the
                // whole sheet for the custom-view path (the fs dark
                // strip/restore pair); these counters are the belt for
                // every fs path the strip cannot reach — an in-page
                // fullscreen where the sheet is still present.
                + "video:fullscreen{filter:contrast(1.25) hue-rotate(-180deg)"
                + " invert(1)!important;}"
                + ":fullscreen{filter:contrast(1.25) hue-rotate(-180deg)"
                + " invert(1)!important;}"
                + "::backdrop{filter:contrast(1.25) hue-rotate(-180deg)"
                + " invert(1)!important;}"
                + ":fullscreen video,:fullscreen img,:fullscreen picture,"
                + ":fullscreen canvas,:fullscreen svg,:fullscreen iframe"
                + "{filter:none!important;}"
                // v1.4.37-beta55 — THE TRUE-COLOR ARM (the brain's beta55
                // brief, MAINTAINER 6caa422): the lossless-render fix law.
                // .__boltTC = an UNFILTERED clone of a preserved colourful
                // IMG/inline SVG, lifted into the TOP LAYER as a popover=manual
                // element (the one mechanism that escapes the root filter — the
                // lab measured the DECLARED hex under this exact sheet). Every
                // UA popover style is overridden !important; the geometry rides
                // inline-important writes (the inset:auto here beats a plain
                // inline left/top — the lab's own corpse). The clone subtree is
                // filter:none (the type-selector counters below never reach it;
                // class specificity beats them). .__boltTCH = the ORIGINAL under
                // the clone: opacity:0 keeps it hit-testable (clicks/hovers land
                // on the real element — the lab's elementFromPoint read). The
                // mute: a site dialog[open] (its own top-layer element, shown
                // before or after the clones) hides every clone — a logo clone
                // must never float over a site modal; the darkSmartJs tcSync
                // toggles html.__boltTCMute.
                // v1.4.37-beta61 — THE DOC-ANCHOR: position:absolute (not
                // fixed) at DOCUMENT coordinates — the clone scrolls WITH
                // the content on the compositor (zero JS during document
                // scroll, pixel-locked by construction; the P0 lab:
                // scripts/v1437g — the top-layer popover's containing block
                // is the ICB at document origin, whatever body carries; the
                // inset:auto+margin:0 overrides stay load-bearing — the UA
                // popover auto-margins otherwise shift the box).
                + ".__boltTC{position:absolute!important;inset:auto!important;margin:0"
                + "!important;padding:0!important;border:0!important;background:"
                + "transparent!important;overflow:visible!important;pointer-events:"
                + "none!important;}"
                + ".__boltTC *{filter:none!important;}"
                + ".__boltTC svg,.__boltTC img{display:block!important;}"
                + ".__boltTCH{opacity:0!important;}"
                + "html.__boltTCMute .__boltTC{visibility:hidden!important;}";
    }

    /** v1.4.37-beta72 — THE DARK READER STYLE PORT (the owner's ask:
     *  "port the Dark Reader extension style to bolt to deal with dark
     *  modes more consistently and better"). Adopts Dark Reader's FILTER
     *  mode style-sheet shape — the @media screen wrapper, the leading
     *  rule (the root filter with the brightness/contrast/sepia/grayscale
     *  knobs), the reverse rule (invert(100%) hue-rotate(180deg) on the
     *  media family), the fullscreen fix, and the page background — for
     *  more consistent dark modes. Dark Reader is MIT-licensed; this
     *  mirrors its filter-mode template (see THIRDPARTY.md). */
    public static String darkReaderCss() {
        return "@media screen {"
                + "/* Leading rule */"
                + "html {"
                + "-webkit-filter: invert(100%) hue-rotate(180deg) !important;"
                + "filter: invert(100%) hue-rotate(180deg) !important;"
                + "}"
                + "/* Reverse rule */"
                + "img, video, picture, canvas, svg, iframe, embed, object, "
                + "[role=\"img\"], [style*=\"background-image:url(\"], "
                + "[style*=\"background-image: url(\"] {"
                + "-webkit-filter: invert(100%) hue-rotate(180deg) !important;"
                + "filter: invert(100%) hue-rotate(180deg) !important;"
                + "}"
                + "/* Full screen */"
                + ":-webkit-full-screen, :-webkit-full-screen * {"
                + "-webkit-filter: none !important;"
                + "filter: none !important;"
                + "}"
                + ":-moz-full-screen, :-moz-full-screen * {"
                + "-webkit-filter: none !important;"
                + "filter: none !important;"
                + "}"
                + ":fullscreen, :fullscreen * {"
                + "-webkit-filter: none !important;"
                + "filter: none !important;"
                + "}"
                + "/* Page background */"
                + "html {"
                + "background: rgb(255,255,255) !important;"
                + "}"
                + "}";
    }

    public static String darkReaderFilterCss() { return darkReaderCss(); }
    public static String darkReaderStyle() { return darkReaderCss(); }
    public static String darkReaderStyleSheet() { return darkReaderCss(); }
    public static String darkReaderFilter() { return darkReaderCss(); }


    /** v1.3.94 — THE ASK STEP (the field spec, verbatim: "If browser is in
     *  dark mode, make bolt ask the website to turn on the websites designed
     *  dark mode it self. If there is no dark mode designed by the website,
     *  then fall back to manual smart inversion"). The ASKING half is
     *  already wired: the dark skins carry android:isLightTheme=false, so
     *  WebView (93+) answers prefers-color-scheme: dark for every page —
     *  github/vscode then paint their OWN dark a beat after onLoad (the
     *  v1.3.93 field log: "dark native-site" then "dark late-flip" on the
     *  same load = the old flow inverted the light first paint and pulled
     *  2.5 s later — a white flash + flip on EVERY page view of a
     *  scheme-aware site). This probe answers the OTHER half: does THIS
     *  page implement a dark mode at all? A page that declares one must
     *  NEVER see the inversion — Bolt waits (bounded) for its own dark
     *  instead; a page with no declaration can never self-dark, so the
     *  fallback inversion lands immediately, exactly as before.
     *  Signals, cheap-to-trusted:
     *  (a) <meta name="color-scheme"> mentioning dark;
     *  (b) computed color-scheme on <html> mentioning dark;
     *  (c) ANY accessible stylesheet carrying an @media rule keyed on
     *      prefers-color-scheme (the page RESPONDS to the hint —
     *      cross-origin sheets are skipped per-sheet by the try/catch;
     *      capped at 2000 rules a sheet so a huge SPA never janks);
     *  (d) a theme MACHINERY on <html> (data-theme/data-mode/
     *      data-color-mode set to anything = a themed SPA that may flip
     *      after its data arrives, or a dark/night class already set). */
    public static String askDarkJs() {
        return "(function(){try{"
                // (a) meta color-scheme mentions dark
                + "try{var m=document.querySelector('meta[name=\"color-scheme\"]');"
                + "if(m&&/dark/i.test(m.getAttribute('content')||''))return '1';}catch(e){}"
                // (b) computed color-scheme mentions dark
                + "try{var s=getComputedStyle(document.documentElement).colorScheme||'';"
                + "if(/dark/i.test(s))return '1';}catch(e){}"
                // (c) a stylesheet rule keyed on prefers-color-scheme
                + "try{var ss=document.styleSheets;"
                + "for(var i=0;i<ss.length;i++){var rs=null;"
                + "try{rs=ss[i].cssRules;}catch(e){continue;}"
                + "if(!rs)continue;"
                + "for(var j=0;j<rs.length&&j<2000;j++){var r=rs[j];"
                + "if(r&&r.media&&((r.media.mediaText||'').indexOf('prefers-color-scheme')>=0))return '1';}}}catch(e){}"
                // (d) themed-SPA machinery on <html>
                + "try{var h=document.documentElement;"
                + "var at=['data-theme','data-mode','data-color-mode','data-theme-mode'];"
                + "for(var k=0;k<at.length;k++){if(h.getAttribute(at[k]))return '1';}"
                + "if(/(^|\\s)(dark|theme-dark|dark-mode|night|nightmode)(\\s|$)/i.test(h.className||''))return '1';}catch(e){}"
                + "return '0';}catch(e){return '0'}})()";
    }

    /**
     * v1.4.37-beta26 (P2) — THE SPA ROUTE RE-PROBE (the zai class: "the
     * dark mode does not forcibly apply to a lot of sites like zai").
     * THE CORPSE: the dark decision chain runs ONCE per (WebView,
     * document) — the per-document token (the v1.4.35 gate, a CORRECT law
     * for its own corpse) also froze the verdict for every LATER ROUTE of
     * the same SPA document: z.ai's first document read native-dark (its
     * dark shell), the inversion never landed, and the LIGHT chat route
     * that replaced it a beat later kept the stale verdict forever —
     * "does not force" in the field. THE LAW: on a SAME-DOCUMENT route
     * change (a real url change with the token already spoken for), the
     * verdict re-decides — but ONLY when the page carries NO Bolt
     * inversion (the bolt-darkcss style element is absent): a probe on
     * Bolt's own inverted page cannot tell site-dark from bolt-dark (the
     * run-token law's own reason), so an inverted page keeps its state
     * (no flash, no double-dark — SPAs keep one theme across routes in
     * practice) while an UN-inverted page re-probes honestly and a route
     * that turned LIGHT finally gets its inversion. Answers: "skip"
     * (Bolt's inversion is live — keep it), else the probe's own
     * "1"/"0".
     */
    /**
     * v1.4.37-beta28 (P4) - THE SCHEME ASK (the field report verbatim:
     * "the dark mode detection is not accurate as it is not asking the
     * website for it's built in dark mode availability before falling
     * back to inversion"). THE LAW: a doc-start patch that ANSWERS the
     * website's own question before it can even ask it - when Bolt's
     * dark is ON for this host and the WebView's real color scheme
     * still reads light, matchMedia('(prefers-color-scheme: dark)')
     * reports dark for every JS-side theme check (a stubbed
     * MediaQueryList; the listener arms are silent no-ops - a theme
     * that flips at runtime keeps its own listeners on the REAL object
     * through the untouched om reference). The site's own dark mode
     * then ACTIVATES itself - its real colors, its own avatars and
     * logos untouched - and the commit probe's native-site branch
     * honors it (no inversion for a site that just darkened itself).
     * The CSS-level @media scheme rides the renderer's real scheme
     * (unchanged by any JS patch - the honest half); the patch arms the
     * JS-side theme machinery. Idempotent (the window marker); a real
     * dark scheme or an absent matchMedia leaves everything untouched.
     */
    public static String darkSchemeJs() {
        return "(function(){try{"
                + "if(window.__boltScheme)return;"
                + "window.__boltScheme=1;"
                + "var om=window.matchMedia;"
                + "if(typeof om!=='function')return;"
                // v1.4.37-beta33 (P3) — THE STUB'S OWN UNDO (the
                // light-mode residue's third home): the clear must be able
                // to RESTORE the real matchMedia — the original function is
                // saved under window.__boltMM the moment the stub arms
                // (darkClearJs swaps it back and deletes both markers, so
                // an OFF-state page re-reads its theme honestly).
                // v1.4.37-beta43 (P1) — THE HONEST MARKER (moved below the
                // real check): __boltMM now exists ONLY when matchMedia is
                // actually WRAPPED — the readbacks' stub= field finally
                // means "the compensating stub is armed" instead of "the
                // stub script ran". A renderer that truly reads dark (the
                // beta43 theme-flag leg) self-disarms HERE: __boltMM
                // absent, stub=0, and theme commit reads renderer=1
                // stub=0 — the stable GREEN line for a resolved-dark site;
                // renderer=0 stub=1 stays the torn-page class it always
                // named.
                + "var real=null;try{real=om.call(window,'(prefers-color-scheme: dark)');}catch(e){}"
                + "if(real&&real.matches)return;"
                + "try{window.__boltMM=om;}catch(e){}"
                + "window.matchMedia=function(q){try{"
                + "q=String(q);"
                + "if(q.indexOf('prefers-color-scheme')>=0&&q.indexOf('dark')>=0"
                + "&&q.indexOf('light')<0){"
                + "return{matches:true,media:q,onchange:null,"
                + "addListener:function(){},removeListener:function(){},"
                + "addEventListener:function(){},removeEventListener:function(){},"
                + "dispatchEvent:function(){return false;}};}"
                + "}catch(e){}"
                + "return om.call(window,q);};"
                + "}catch(e){}})()";
    }

    public static String darkSpaProbeJs() {
        // v1.4.37-beta46 (P1) — the inner probe is darkIsNowJs now (the
        // presence-vs-paint law): a SPA route re-decides by the page's
        // CURRENT paint, not its declared capability — the cricinfo class
        // (capability dark, paint light) must re-force on a light route,
        // never ride the native hold.
        return "(function(){try{"
                + "if(document.getElementById('bolt-darkcss'))return 'skip';"
                + "return " + darkIsNowJs() + ";"
                + "}catch(e){return 'skip'}})()";
    }

    /**
     * v1.4.37-beta29 (P4) — THE DOCUMENT-START DARK SEED (the field
     * report: "I want it to happen faster"). THE CORPSE: the inversion
     * only ever landed at the COMMIT pass — an async evaluateJavascript
     * roundtrip AFTER the first visible paint — so every repeat visit of
     * a dark host painted LIGHT for a frame (or two, on a loaded UI
     * thread) before the root filter arrived. THE LAW: for a host whose
     * SESSION verdict already reads LIGHT (the cache branch at commit
     * would invert it anyway, without probing), the armCosmeticDocStart
     * door rides THIS payload in the same document-start script the
     * cosmetic pass rides: the full darkFallbackCss lands under the SAME
     * 'bolt-darkcss' id BEFORE the page's first paint — zero white flash,
     * zero eval roundtrip, dark at first frame. The darkSmartJs walk
     * stays at commit (it needs the DOM); the commit-pass cache branch
     * re-applies the identical id (idempotent no-op).
     * v1.4.37-beta47 (FIX 3) — THE SEED-FIRST LAW (the brain's brief:
     * kill the white->invert flash): the seed fires when resolved-dark
     * AND the verdict is anything but native-dark (cache LIGHT — the
     * beta29 law — OR cache UNKNOWN, the FIRST visit, OR a per-site
     * dark override), so the root inversion paints at doc-start and the
     * exclusion walk refines at commit. The v1.4.17 unknown-host law is
     * SUPERSEDED on its own terms: the native-dark protection moved
     * INTO the payload as THE SEED GUARD (see darkPreseedJs) — the
     * injected script reads the page's own paint at doc-start and SKIPS
     * the injection on a page that already paints dark (github
     * logged-in serves html[data-color-scheme=dark]: no seed, no
     * double-invert flash, whatever the cache says); a page that paints
     * dark later (the async-dark class) is healed by the standing
     * late-flip/commit chain exactly as before. Unknown hosts keep — a native-dark site must never be
     * pre-seeded into a white flash (the v1.4.17 law stands).
     */
    public static String darkPreseedJs() {
        return darkPreseedJs("");
    }

    /** v1.4.37-beta31 (P2) — THE MANUAL DARK FIXES (the field's ask:
     *  "give me the ability to manually change stuff like what needs
     *  to be inverted extra etc."): a per-site directive text the user
     *  edits in the site sheet; every line is one lever on the dark
     *  engine's verdict for THIS host:
     *    + sel  — invert EXTRA: the subtree rides one more inversion (F)
     *             — the thing the engine missed paints dark with the page;
     *    - sel  — never invert: the subtree keeps its FACE VALUE (F^-1)
     *             — the wrongly-inverted block paints as the site drew it;
     *    x sel  — hide in dark: display:none (the ad-shaped leftovers).
     *  The sheet rides beside bolt-darkcss as bolt-darkfix (idempotent
     *  same-id replace), and darkClearJs takes it out with the rest. The
     *  CSS is ALWAYS !important — a manual fix must beat the walk's
     *  classes and the site's own styles alike. The directive parser is
     *  strict- defensive: a malformed line is dropped, never breaks the
     *  sheet. (single-quoted JS only — the extractor law) */
    public static String darkFixCss(String directives) {
        if (directives == null || directives.isEmpty()) return "";
        StringBuilder sb = new StringBuilder();
        String[] lines = directives.split("\n");
        for (String raw : lines) {
            String line = raw == null ? "" : raw.trim();
            if (line.isEmpty() || line.length() < 3 || line.length() > 400) continue;
            char op = line.charAt(0);
            String sel;
            if (op == '+' || op == '-' || op == 'x') {
                sel = line.substring(1).trim();
            } else {
                continue;   // a directive always names its lever first
            }
            if (sel.isEmpty() || sel.indexOf('<') >= 0) continue;   // selectors only, never markup
            // cssEscape the selector into a JS string literal (the sheet
            // injects through cssInjectOnce's single-quoted textContent)
            String safe = sel.replace("\\", "\\\\").replace("'", "\\'");
            if (op == '+') {
                sb.append(safe).append("{filter:invert(1) hue-rotate(180deg)"
                        + " contrast(0.8)!important;}");
            } else if (op == '-') {
                sb.append(safe).append("{filter:contrast(1.25) hue-rotate(-180deg)"
                        + " invert(1)!important;}");
            } else {
                sb.append(safe).append("{display:none!important;}");
            }
        }
        return sb.toString();
    }

    /** v1.4.37-beta31 (P2) — the preseed with the site's manual fix sheet
     *  riding beside the dark sheet (a known-light host with user fixes
     *  gets BOTH sheets before first paint). */
    public static String darkPreseedJs(String fixCss) {
        // v1.4.37-beta47 (FIX 3) — THE SEED GUARD (the doc-start isDarkNow
        // law, the same paint-first ladder darkIsNowJs rides, trimmed to the
        // signals an empty document can answer): the paint lead reads
        // html/body grounds (document.body may be null at document start —
        // the html leg alone still speaks), the light-text test rides when
        // a body exists, THE VETO (a painted LIGHT canvas silences the
        // capability family — presence never overrides paint, the beta46
        // law) stands before the transparent-ground family, and the family
        // (color-scheme first token, the meta theme-color when the head
        // has parsed it, the html theme attributes) speaks only on
        // transparent grounds. DARK -> the sheet is NOT injected (a page
        // already painting dark owns its colors; __boltDkPre=0 names the
        // skip in the audit) — everything else seeds (the white-flash
        // kill). (single-quoted JS only — the extractor law)
        return "(function(){try{"
                + "function lumOf(c){try{if(!c||c==='transparent')return null;"
                + "if(c.charAt(0)==='#'){var h=c.slice(1);"
                + "if(h.length===3)h=h.charAt(0)+h.charAt(0)+h.charAt(1)+h.charAt(1)+h.charAt(2)+h.charAt(2);"
                + "if(h.length===6&&!/[^0-9a-f]/i.test(h))"
                + "return (0.2126*parseInt(h.slice(0,2),16)+0.7152*parseInt(h.slice(2,4),16)"
                + "+0.0722*parseInt(h.slice(4,6),16))/255;return null;}"
                + "var m=c.match(/rgba?\\(([\\d.]+)[,\\s]+([\\d.]+)[,\\s]+([\\d.]+)(?:[,/\\s]+([\\d.]+))?\\)/);"
                + "if(!m)return null;var a=m.length>4?parseFloat(m[4]):1;if(a<0.35)return null;"
                + "return (0.2126*parseFloat(m[1])+0.7152*parseFloat(m[2])+0.0722*parseFloat(m[3]))/255;}catch(e){return null}}"
                // the paint lead: html then body grounds (the veto evidence)
                + "var dark=false,painted=false,bg=null;"
                + "try{var e0=document.documentElement;"
                + "var l0=lumOf(getComputedStyle(e0).backgroundColor);"
                + "if(l0!==null){if(l0<0.16)dark=true;else{bg=l0;painted=true;}}}catch(x){}"
                + "if(!dark&&document.body){try{"
                + "var l1=lumOf(getComputedStyle(document.body).backgroundColor);"
                + "if(l1!==null){if(l1<0.16)dark=true;else if(bg===null){bg=l1;painted=true;}}}catch(x){}}"
                // (5) the text test: light text over a dark-ish ground
                + "if(!dark&&document.body&&bg!==null&&bg<=0.35){try{"
                + "var t0=lumOf(getComputedStyle(document.body).color);"
                + "if(t0!==null&&t0>=0.55)dark=true;}catch(x){}}"
                // THE VETO: a painted LIGHT canvas silences the family
                + "if(!dark&&!(painted&&bg!==null&&bg>=0.16)){"
                // (2) color-scheme: dark, first token (transparent grounds)
                + "try{var sch=getComputedStyle(document.documentElement).colorScheme||'';"
                + "if(/^\\s*dark\\b/i.test(sch))dark=true;}catch(x){}"
                // (3) meta theme-color (when the head has parsed it)
                + "try{var mt=document.querySelector('meta[name=\"theme-color\"]');"
                + "if(mt){var l2=lumOf(mt.getAttribute('content'));"
                + "if(l2!==null&&l2<0.16)dark=true;}}catch(x){}"
                // (4) the html theme attributes (the github family)
                + "try{var h=document.documentElement;"
                + "var ats=['data-theme','data-mode','data-color-mode','data-theme-mode','data-color-scheme','color-scheme'];"
                + "for(var a2=0;a2<ats.length;a2++){var v=h.getAttribute(ats[a2])||'';"
                + "if(/(^|[^a-z])dark([^a-z]|$)/i.test(v))dark=true;}"
                + "if(h.hasAttribute('dark'))dark=true;"
                + "var hc=(h.className||'')+' '+(h.getAttribute('data-color-mode')||'');"
                + "if(/(^|\\s)(dark|theme-dark|dark-mode|night|nightmode)(\\s|$)/i.test(hc))dark=true;}catch(x){}}"
                + "if(dark){try{window.__boltDkPre=0;}catch(x){}return;}"
                + cssInjectOnce("bolt-darkcss", darkFallbackCss())
                + (fixCss == null || fixCss.isEmpty() ? "" :
                        cssInjectOnce("bolt-darkfix", fixCss))
                + "window.__boltDkPre=1;"
                + "}catch(e){}})()";
    }

    /** v1.3.87 — THE ALREADY-DARK PROBE (the field report: "the dark site
     *  is not properly detecting if the website is already dark and ends
     *  up inversing on the dark website making it white"). Runs BEFORE the
     *  inversion CSS is injected; returns "1" when the page paints itself
     *  dark already.
     *  v1.3.91 — THE SMART PROBE (round 2; the v1.3.90 report: "the dark
     *  mode still sucks, does not properly detect sites with good dark
     *  modes already and inverts it"). Six signals now, in trust order:
     *  (1) html/body computed background (a real painted color, alpha-gated);
     *  (2) color-scheme whose FIRST token is dark (the page declares its
     *  own canvas dark);
     *  (3) a dark meta theme-color (GitHub & friends);
     *  (4) THEME ATTRIBUTES — html[data-theme=data-mode=data-color-mode
     *  ~=dark] or html.dark / [data-dark] / dark-mode theme classes (the
     *  YouTube [dark], Reddit, X [data-theme] family — most popular sites
     *  flip their theme through exactly these);
     *  (5) THE TEXT TEST — body text luminance >= 0.55 over a background
     *  <= 0.35 = light-on-dark typography (a dark page that paints its
     *  bg through a wrapper div the html/body check never sees);
     *  (6) ELEMENT SAMPLING — up to 80 visible elements' OPAQUE
     *  backgrounds; >= 60% dark = a dark SPA (the wrapper-div case,
     *  generalized; catches the sites that paint late or through
     *  absolutely-positioned roots).
     *  Everything else returns "0" — unknown is NOT dark, so inversion
     *  stays the fallback (a wrong white flash beats a double-dark). */
    public static String darkProbeJs() {
        return "(function(){try{"
                + "function lumOf(c){try{if(!c||c==='transparent')return null;"
                + "if(c.charAt(0)==='#'){var h=c.slice(1);"
                + "if(h.length===3)h=h.charAt(0)+h.charAt(0)+h.charAt(1)+h.charAt(1)+h.charAt(2)+h.charAt(2);"
                + "if(h.length===6&&!/[^0-9a-f]/i.test(h))"
                + "return (0.2126*parseInt(h.slice(0,2),16)+0.7152*parseInt(h.slice(2,4),16)"
                + "+0.0722*parseInt(h.slice(4,6),16))/255;return null;}"
                + "var m=c.match(/rgba?\\(([\\d.]+)[,\\s]+([\\d.]+)[,\\s]+([\\d.]+)(?:[,/\\s]+([\\d.]+))?\\)/);"
                + "if(!m)return null;var a=m.length>4?parseFloat(m[4]):1;if(a<0.35)return null;"
                + "return (0.2126*parseFloat(m[1])+0.7152*parseFloat(m[2])+0.0722*parseFloat(m[3]))/255;}catch(e){return null;}}"
                // (1) html then body computed background
                + "var els=[document.documentElement,document.body];"
                + "var bodyBg=null;"
                + "for(var i=0;i<els.length;i++){try{if(!els[i])continue;"
                + "var l=lumOf(getComputedStyle(els[i]).backgroundColor);"
                + "if(l!==null){if(l<0.16)return '1';if(bodyBg===null)bodyBg=l;}}catch(x){}}"
                // (2) color-scheme: dark (first token)
                + "try{var sch=getComputedStyle(document.documentElement).colorScheme||'';"
                + "if(/^\\s*dark\\b/i.test(sch))return '1';}catch(x){}"
                // (3) meta theme-color
                + "try{var mt=document.querySelector('meta[name=\"theme-color\"]');"
                + "if(mt){var c=mt.getAttribute('content');var l2=lumOf(c);"
                + "if(l2!==null&&l2<0.16)return '1';}}catch(x){}"
                // (4) theme attributes on <html> (the YouTube/Reddit/X family)
                + "try{var h=document.documentElement;"
                + "var attrs=['data-theme','data-mode','data-color-mode','data-theme-mode','color-scheme'];"
                + "for(var a2=0;a2<attrs.length;a2++){var v=h.getAttribute(attrs[a2])||'';"
                + "if(/(^|[^a-z])dark([^a-z]|$)/i.test(v))return '1';}"
                + "if(h.hasAttribute('dark'))return '1';"
                + "var hc=(h.className||'')+' '+(h.getAttribute('data-color-mode')||'');"
                + "if(/(^|\\s)(dark|theme-dark|dark-mode|night|nightmode)(\\s|$)/i.test(hc))return '1';}catch(x){}"
                // (5) the text test: light text over a dark-ish ground
                + "try{if(document.body){"
                + "var t=lumOf(getComputedStyle(document.body).color);"
                + "if(t!==null&&t>=0.55&&(bodyBg!==null&&bodyBg<=0.35))return '1';}}catch(x){}"
                // (6) element sampling: >=60% of OPAQUE visible bgs are
                // dark. v1.4.37-beta24 (P2) — THE AREA-WEIGHT LAW (the
                // field report: 'the dark mode does not forcibly apply
                // to a lot of sites like zai' — a mixed SPA whose dark
                // sidebar/drawer dominates the ELEMENT count while its
                // big content pane is LIGHT read native-dark on the
                // count and never got the inversion). The verdict is now
                // weighted by VISIBLE AREA: a big light content pane
                // outweighs a column of small dark drawers. The dark
                // fraction rides r.width*r.height sums. (no double
                // quotes in body comments — the JS extractor's law)
                + "try{if(document.body){var all=document.body.querySelectorAll('*');"
                + "var dark=0,area=0,n2=0,darkA=0;"
                + "for(var j=0;j<all.length&&n2<80;j++){var e2=all[j];"
                + "try{var r2=e2.getBoundingClientRect();"
                + "if(r2.width<50||r2.height<20)continue;"
                + "var bl=lumOf(getComputedStyle(e2).backgroundColor);"
                + "if(bl===null)continue;"
                + "var a2=Math.round(r2.width*r2.height);"
                + "if(a2<1)a2=1;area+=a2;n2++;"
                + "if(bl<0.16){dark++;darkA+=a2;}}catch(x){}}"
                + "if(area>0&&n2>=4&&darkA*2>=area)return '1';}}catch(x){}"
                + "return '0';}catch(e){return '0'}})()";
    }

    /** v1.4.37-beta46 (P1) — THE IS-DARK-NOW PROBE (the cricinfo
     *  per-site-dark corpse; the brief's presence-vs-paint diagnosis,
     *  CONFIRMED LIVE with an instrumented run on the anonymous-github
     *  class: a page that PAINTS WHITE while carrying dark CAPABILITY
     *  signals read native-dark under darkProbeJs — html bg
     *  rgb(255,255,255), meta theme-color #1e2327 (lum 0.134, under
     *  the 0.16 dark bar) — so signal (3) fired on a white page and
     *  Bolt stripped its own paint, leaving the resolved-dark site
     *  LIGHT. THE LAW: the PAINT signals lead and a painted LIGHT
     *  canvas VETOES every capability signal — an opaque html/body
     *  background at >= 0.16 luminance is the page saying it paints
     *  light, and no declaration may override that. The capability
     *  family (the computed color-scheme first token, the meta
     *  theme-color, the html theme attributes) still speaks ONLY on
     *  transparent grounds — the color-scheme canvas law: a
     *  color-scheme: dark page with transparent backgrounds really
     *  does paint a dark canvas (the v1.3.87 white-flash class must
     *  not return; the live probe matrix holds it at 1). Signals, in
     *  order: (1) html/body opaque dark bg; (5) the light-text-over-
     *  dark-ground test; (6) the area-weighted element sampling; then
     *  THE VETO; then (2)(3)(4) on transparent grounds only. The
     *  inversion sheet is a root CSS filter and the walk never writes
     *  backgroundColor, so computed backgrounds stay the page's OWN
     *  paint even under Bolt's force — the late-flip re-check stays
     *  honest (verified live: a light page under the exact bolt-darkcss
     *  sheet still reads 0, a dark page under it still reads 1).
     *  v1.4.37-beta48 (FIX 1) THE RENDERED-VIEWPORT LAW (the brain's
     *  brief; the 12-18 field log's own corpse: m.youtube.com read
     *  isDarkNow=0 at every door - dark force-apply src=commit, then
     *  dark force-hold twice - because the beta46 paint lead read
     *  html/body COMPUTED grounds and YouTube paints its dark APP
     *  through a container over a white/transparent body: the
     *  light-canvas veto fired on the body's own white and the force
     *  inverted the site's own dark into light). THE LAW: the verdict
     *  reads the RENDERED VIEWPORT - elementFromPoint at the CENTER
     *  (weight 4 - the content region owns the visual field) plus the
     *  four 8%-inset CORNERS (weight 1 each), walking each hit's
     *  ancestors to the FIRST OPAQUE background: dark visible paint
     *  => 1 (dw>=4 and dw>lw - the youtube/freebuff/anikoto class
     *  reads DARK: native-apply, its own dark, never force-inverted-
     *  to-light), a LIGHT visible majority (lw>=4 and lw>dw) is THE
     *  VETO (the only veto left - visible light paint silences the
     *  capability family; presence never overrides paint, the beta46
     *  law carried to the pixels the user actually sees), and a
     *  NEUTRAL canvas (transparent grounds) falls to the capability
     *  family exactly as before (the color-scheme canvas law, the
     *  github attrs). The sample's own weights ride window.__boltDkVp
     *  (d<l<x>) for the decision diag read-back (the native-apply /
     *  force-apply / force-hold / late-flip lines carry vp= now). The
     *  html/body fast-path return and the DOM-wide element census are
     *  retired WITH the law: the walk reads the same html/body grounds
     *  as ancestors of whatever the viewport actually shows, and a dark
     *  html under a full-viewport LIGHT container must read LIGHT -
     *  the rendered viewport is the truth, not the root element's own
     *  paint. The sheet stays a root CSS filter and the walk never
     *  writes backgroundColor - the probe stays honest under Bolt's
     *  own force. */
    public static String darkIsNowJs() {
        return "(function(){try{"
                + "function lumOf(c){try{if(!c||c==='transparent')return null;"
                + "if(c.charAt(0)==='#'){var h=c.slice(1);"
                + "if(h.length===3)h=h.charAt(0)+h.charAt(0)+h.charAt(1)+h.charAt(1)+h.charAt(2)+h.charAt(2);"
                + "if(h.length===6&&!/[^0-9a-f]/i.test(h))"
                + "return (0.2126*parseInt(h.slice(0,2),16)+0.7152*parseInt(h.slice(2,4),16)"
                + "+0.0722*parseInt(h.slice(4,6),16))/255;return null;}"
                + "var m=c.match(/rgba?\\(([\\d.]+)[,\\s]+([\\d.]+)[,\\s]+([\\d.]+)(?:[,/\\s]+([\\d.]+))?\\)/);"
                + "if(!m)return null;var a=m.length>4?parseFloat(m[4]):1;if(a<0.35)return null;"
                + "return (0.2126*parseFloat(m[1])+0.7152*parseFloat(m[2])+0.0722*parseFloat(m[3]))/255;}catch(e){return null}}"
                // (1) html/body grounds — the TEXT TEST's own ground read
                // (the fast-path return is RETIRED: the viewport sample
                // below walks the same grounds as ANCESTORS of whatever
                // the viewport actually shows, and a dark html under a
                // full-viewport LIGHT container must read LIGHT)
                + "var els=[document.documentElement,document.body];"
                + "var bodyBg=null;"
                + "for(var i=0;i<els.length;i++){try{if(!els[i])continue;"
                + "var l=lumOf(getComputedStyle(els[i]).backgroundColor);"
                + "if(l!==null&&bodyBg===null)bodyBg=l;}catch(x){}}"
                // (5) the text test: light text over a dark-ish ground
                + "try{if(document.body){"
                + "var t=lumOf(getComputedStyle(document.body).color);"
                + "if(t!==null&&t>=0.55&&(bodyBg!==null&&bodyBg<=0.35))return '1';}}catch(x){}"
                // (6) THE VIEWPORT SAMPLE (beta48 — THE RENDERED-VIEWPORT
                // LAW): elementFromPoint at the CENTER (weight 4 — the
                // content region owns the visual field) + the four 8%-
                // inset CORNERS (weight 1 each); each point walks its
                // hit's ancestors to the FIRST OPAQUE background. The
                // dark side dominating (dw>=4 and dw>lw) = dark visible
                // paint => 1; a LIGHT visible majority (lw>=4 and lw>dw)
                // = THE VETO; neutral/transparent grounds fall to the
                // capability family below. The weights ride
                // window.__boltDkVp for the decision diag read-back.
                // (no double quotes in body comments — the extractor law)
                + "var dw=0,lw=0,xw=0;"
                + "try{var W2=window.innerWidth||document.documentElement.clientWidth||360;"
                + "var H2=window.innerHeight||document.documentElement.clientHeight||640;"
                + "var pts=[[W2/2,H2/2,4],[W2*0.08,H2*0.08,1],[W2*0.92,H2*0.08,1],"
                + "[W2*0.08,H2*0.92,1],[W2*0.92,H2*0.92,1]];"
                + "for(var p2=0;p2<pts.length;p2++){"
                + "var wt2=pts[p2][2];"
                + "try{var n2=document.elementFromPoint(pts[p2][0],pts[p2][1]);"
                + "var seen=null;"
                + "while(n2&&seen===null){"
                + "var bl2=lumOf(getComputedStyle(n2).backgroundColor);"
                + "if(bl2!==null){seen=bl2<0.16?'d':'l';}"
                + "n2=n2.parentElement;}"
                + "if(seen==='d')dw+=wt2;else if(seen==='l')lw+=wt2;else xw+=wt2;"
                + "}catch(x){xw+=wt2;}}"
                + "}catch(x){}"
                // v1.4.37-beta56 — THE GROUNDS SEGMENT (the brain's beta56
                // brief): the vp diag carries g=dk|lt|tr — the PAGE GROUNDS
                // the bodyBg read above already computes (html-FIRST: the
                // CSS canvas law — an opaque html background IS the page
                // ground; a transparent html falls to the body's; the brief
                // said body-first, the canvas order is the one that cannot
                // false-dark a white-html/dark-body-panel page — the
                // disagreement rides HANDBACK §6) — so the light-veto
                // below can consult it: a LIGHT viewport over DARK grounds
                // is a light CONTENT island, not a light page.
                + "var gd='tr';"
                + "if(bodyBg!==null)gd=(bodyBg<0.16?'dk':'lt');"
                + "try{window.__boltDkVp='d'+dw+'l'+lw+'x'+xw+'g'+gd;}catch(e){}"
                + "if(dw>=4&&dw>lw)return '1';"
                // v1.4.37-beta58 — THE APPLIED-DARK-THEME CONSULT (the
                // brain's beta58 brief, MAINTAINER 966a39f; the owner's
                // 12-21 13:40 beta57 log: chess.com reads cache-light, so
                // the settle never armed and the force-hold re-probe kept
                // reading the veto below — the bright board covered the
                // viewport, the wrapper theme left the html/body grounds
                // light (g=lt), and the light-veto returned '0' BEFORE
                // the applied-theme family ever ran: the site's own dark
                // was INVISIBLE to the verdict and Bolt's sheet sat over
                // it = DOUBLE-INVERT = BRIGHT. THE LAW: the applied-theme
                // family (the computed color-scheme:dark token, the html
                // theme attrs, the bare dark attr, the html dark class)
                // rides BEFORE the viewport light-veto — an APPLIED dark
                // theme outranks a light CONTENT island (the board) ->
                // native-dark, in BOTH cache paths (the verdict function
                // is what every door reads). The dw branch above still
                // wins first (a dark viewport never needs the family —
                // the youtube guard); the veto below still guards the
                // NO-applied-theme light page (cricinfo's color-scheme
                // reads light, no dark attrs); the meta stays AFTER the
                // veto (the meta-only anonymous-github class). The blocks
                // moved WHOLE — one attrs list, the old post-veto copies
                // retired, no family drift.
                + "try{var sch=getComputedStyle(document.documentElement).colorScheme||'';"
                + "if(/^\\s*dark\\b/i.test(sch))return '1';}catch(x){}"
                // the html theme-attr consult (moved with the family —
                // the same six attrs the seed guard and the SPA probe
                // read: the doors speak the SAME family, now also in the
                // same order relative to their own vetoes)
                + "try{var h=document.documentElement;"
                + "var attrs=['data-theme','data-mode','data-color-mode','data-theme-mode','data-color-scheme','color-scheme'];"
                + "for(var a2=0;a2<attrs.length;a2++){var v=h.getAttribute(attrs[a2])||'';"
                + "if(/(^|[^a-z])dark([^a-z]|$)/i.test(v))return '1';}"
                + "if(h.hasAttribute('dark'))return '1';"
                + "var hc=(h.className||'')+' '+(h.getAttribute('data-color-mode')||'');"
                + "if(/(^|\\s)(dark|theme-dark|dark-mode|night|nightmode)(\\s|$)/i.test(hc))return '1';}catch(x){}"
                // v1.4.37-beta56 — THE GROUNDS-AWARE VETO: a LIGHT visible
                // majority over DARK grounds is a light CONTENT ISLAND (the
                // chess.com corpse: the bright board is legitimate content
                // on a native-dark page — the beta48 veto force-inverted the
                // native-dark UI to BRIGHT). Dark grounds -> '1' (the page
                // is native-dark; Bolt never force-inverts it). Light or
                // transparent grounds keep the veto — presence never
                // overrides paint (the beta46/cricinfo law).
                + "if(lw>=4&&lw>dw){"
                + "if(gd==='dk')return '1';"
                + "return '0';}"
                // (3) meta theme-color — the anonymous-github misfire
                // class; the veto above is what keeps it honest
                + "try{var mt=document.querySelector('meta[name=\"theme-color\"]');"
                + "if(mt){var c=mt.getAttribute('content');var l2=lumOf(c);"
                + "if(l2!==null&&l2<0.16)return '1';}}catch(x){}"
                // v1.4.37-beta56 — THE GROUNDS-AWARE VETO: a LIGHT visible
                // majority over DARK grounds is a light CONTENT ISLAND (the
                // chess.com corpse: the bright board is legitimate content
                // on a native-dark page — the beta48 veto force-inverted the
                // native-dark UI to BRIGHT). Dark grounds -> '1' (the page
                // is native-dark; Bolt never force-inverts it). Light or
                // transparent grounds keep the veto — presence never
                // overrides paint (the beta46/cricinfo law).
                + "if(lw>=4&&lw>dw){"
                + "if(gd==='dk')return '1';"
                + "return '0';}"
                // (3) meta theme-color — the anonymous-github misfire
                // class; the veto above is what keeps it honest
                + "try{var mt=document.querySelector('meta[name=\"theme-color\"]');"
                + "if(mt){var c=mt.getAttribute('content');var l2=lumOf(c);"
                + "if(l2!==null&&l2<0.16)return '1';}}catch(x){}"
                // (3) meta theme-color — the anonymous-github misfire
                // class; the veto above is what keeps it honest
                + "try{var mt=document.querySelector('meta[name=\"theme-color\"]');"
                + "if(mt){var c=mt.getAttribute('content');var l2=lumOf(c);"
                + "if(l2!==null&&l2<0.16)return '1';}}catch(x){}"
                + "return '0';}catch(e){return '0'}})()";
    }

    /** v1.4.37-beta64 — THE CAPABILITY CONSULT (the ChatGPT leg's own
     *  gate, read at the commit door's light path BEFORE the force):
     *  '1' only when BOTH hold —
     *    (a) the page's computed color-scheme DECLARES it renders dark
     *        (the color-scheme: dark / dark light family — chatgpt.com,
     *        claude.ai, every streaming SPA that follows the OS scheme),
     *        and
     *    (b) the RENDERER's own scheme IS dark (matchMedia prefers-
     *        color-scheme: dark — the night renderer's assert; without
     *        it a capability page would never self-darken and the settle
     *        would hold a light page half a second for nothing).
     *  A LIGHT-only color-scheme page (cricinfo's class) answers '0' —
     *  presence never overrides paint, the beta46 law; the applied-theme
     *  consult inside darkIsNowJs already answers '1' for a page whose
     *  dark APPLIED at commit — THIS consult names the page that WILL
     *  self-darken a beat later (the streaming-SPA gap the settle now
     *  owns). Never throws; '0' on any failure (the force stays the
     *  fallback). (single-quoted JS only — the extractor law) */
    public static String darkCapableJs() {
        return "(function(){try{"
                + "try{var mm=window.matchMedia&&window.matchMedia("
                + "'(prefers-color-scheme: dark)');"
                + "if(!mm||!mm.matches)return '0';}catch(e){return '0';}"
                + "try{var sch=getComputedStyle(document.documentElement)"
                + ".colorScheme||'';"
                + "if(/(^|\\s)dark(\\s|$)/i.test(sch))return '1';}catch(e){}"
                + "try{var mt=document.querySelector("
                + "'meta[name=\\\"color-scheme\\\"]');"
                + "if(mt){var c=(mt.getAttribute('content')||'');"
                + "if(/(^|\\s)dark(\\s|$)/i.test(c))return '1';}}catch(e){}"
                + "return '0';}catch(e){return '0'}})()";
    }

    /** v1.4.23 — THE DEFAULT-FLIP ROUND (fresh hand-written code on the
     *  v1.4.21 walk; the v1.4.21 uiCtx ancestor-guessing family is retired).
     *  THE FIELD LAW (the round-4 lesson): small menu/hamburger glyphs kept
     *  staying black on the inverted dark page because the media family is
     *  un-inverted and the old heuristics only flipped icons they could
     *  GUESS were chrome (icon-named, or wrapped in button/header/nav
     *  within 6 levels). The default is now the other way round:
     *  (A) DEFAULT-FLIP — a small media element (longest edge <= 64 px,
     *      IMG or SVG) rides the page inversion (gets the IC class) BY
     *      DEFAULT; it stays un-inverted ONLY when it is clearly CONTENT:
     *      larger than 64 px, banner-shaped (aspect ratio >= 2.5), or
     *      photo-classed inside article/main/p/figure.
     *      v1.4.24 — THE MONOCHROME-GLYPH LOOSEN (the over-keep corpse:
     *      the census line dark icons auth.meta.com small=7 ic=0 ni=0
     *      rescue=0 — seven small media ALL classed content, none
     *      inverted; when they are UI glyphs they stay dark on the dark
     *      page): a small element that paints only GRAYS (monoOf — SVG
     *      fill/stroke grayish or extreme-luminance, IMG with tiny
     *      intrinsic dimensions) is a UI GLYPH and rides the inversion
     *      even inside photo context, even banner-shaped. Large photos
     *      and banner-shaped COLORFUL images stay content. The census
     *      counts mono now (the next field report reads it back).
     *  (B) FONT-ICON GUARANTEE — v1.4.25 — THE RIDE + LIGHT LAW (the
     *      faint-hamburger corpse: the Moodle menu glyph is a Font Awesome
     *      <i class="fa fa-bars"> — not IMG/SVG, so the v1.4.24 icon
     *      classifier skipped it, the census read mono-detected but
     *      ic=0, and the old font-rescue only lifted lum < 0.25 to a
     *      153 mid-gray). Icon-font glyph elements and their
     *      ::before/::after pseudos RIDE THE PAGE INVERSION like text
     *      (dark -> light): never un-inverted, never clamped to a faint
     *      gray — the inv===1 clamp SKIPS icon-font glyphs entirely. A
     *      glyph pinned dark OR MID (lum < 0.55) inside a preserved dark
     *      subtree lifts to the VISIBLE light (rgb(232,232,232)) — inline
     *      on the element (svSave-restorable), and via an !important
     *      pseudo rule (sufficient specificity over any site-pinned
     *      glyph color). The census counts fi so the next field report
     *      reads the glyphs back.
     *  (C) CONTRAST RESCUE — after the walk, one bounded pass over small
     *      un-inverted media that is dark-on-dark (SVG fill/stroke
     *      luminance; same-origin IMG via canvas sample) adds the IC class
     *      so the glyph flips light. Cross-origin images simply fail the
     *      sample and keep their pixels.
     *  (D) CENSUS — the walk publishes window.__boltDarkCount (small/ic/
     *      ni/rescue) and BrowserActivity reads it back for the per-page
     *      Diag line (dark icons <host> ...).
     *  The v1.4.19/v1.4.20 floors ride unchanged: the light-stroke clamp
     *      (clampCss down to lum 0.6), the border thickness bump
     *      (< 1.5 px -> 2 px), the pseudo rule sheet, the media family
     *      un-invert and the parity walk itself.
     *  Chunked (16 ms slices, 40 ms gaps, 3500-element cap) as before; the
     *  observer processes late subtrees through BOTH passes for 12 s. */

    public static String darkSmartJs() {
        return "(function(){try{if(window.__boltDKrun)return;window.__boltDKrun=1;"
                // v1.4.37-beta52 (FIX 3) — THE CRISP ROLLBACK (the
                //  owner DROPPED the blur ask; the beta51 A/B measured):
                //  the whole __boltCR arm RETIRES — the composited layers
                //  (translateZ(0) + will-change:filter) cost memory on the
                //  3GB RMX2020 at ~100 tabs and the owner's eye saw NO
                //  crisp gain; the CR class var, the svgMedia scope test,
                //  the walk pin, the cr census, the __boltCRE sample, the
                //  darkSvgCrispJs reader and the 'dark svgcrisp' line all
                //  go in this round. The color law rides untouched.
                + "var DK='__boltDK',NI='__boltNI',SV='__boltSV',IC='__boltIC',IF='__boltIF',MC='__boltMC';var n=0;"
                // the census object (v1.4.23): per-page decision counts the
                // BrowserActivity diag reads back 2.5 s after the commit
                // v1.4.37-beta47 (FIX 1) — the flags-preserve census: flg
                //  (a small img PRESERVED through the marker ladder) + unk
                //  (a small img PRESERVED through the unknown fallback) —
                //  the device readback the acceptance rides.
                // v1.4.37-beta52 (FIX 2) — vr replaces cr in the
                //  census: the vivid-ride count (rides whose SVG carries
                //  a vivid child paint — the favicon corpse signature;
                //  the next log must read vr=0) beside the cr retirement
                //  (the crisp arm rolled back — the owner dropped blur).
                // v1.4.37-beta61 — the TC doc-anchor census tail: tcm
                //  (1=doc-anchor), tcev (IO evictions at the 24-cap),
                //  tcl (layout re-syncs where the doc rect changed), tci
                //  (inner-scroller records — the gauge); tcs counts the
                //  inner/layout syncs now (the DROP is the scroll-free
                //  proof: document scroll fires none).
                + "var cnt={small:0,ic:0,ni:0,rescue:0,mono:0,fi:0,late:0,keep:0,pix:0,svt:0,cvx:0,clip:0,lg:0,mc:0,mcload:0,flg:0,unk:0,dur:0,mg:0,md:0,mp:0,mi:0,vr:0,tcb:0,tcr:0,tca:0,tcf:0,tccap:0,tcs:0,tcm:0,tcev:0,tcl:0,tci:0,moc:0,mop:0};"
                // v1.4.37-beta55 — THE TRUE-COLOR ARMING at the walk START (the
                // queue must exist before the first markP -> tcQ; the end-of-
                // walk arm DROPPED every first-walk mark — caught in review).
                // Listeners + the 400 ms tick (build/sync/retire) + the
                // beta61 layout doors (load/MO/fonts.ready) + the shared
                // IntersectionObserver; 15 s wide,
                // then only while clones or a queue exist; dead-handed by
                // __boltDKrun; a re-walk kills the previous arm first).
                + "try{tcArm();}catch(x){}"
                // v1.4.37-beta50 — THE AUTOPSY ARRAYS (the first 8 mono
                //  rides + the first 8 NEW-door preserves — the bounded
                //  sample the darkAutopsyJs reader returns beside the census)
                // v1.4.37-beta52 (FIX 2) — __boltVR replaces __boltCRE: the
                //  first 8 VIVID rides (the watchdog sample — the favicon's
                //  door surfaces even under 825 gray-glyph rides) beside the
                //  crisp sample's retirement (the rollback).
                + "try{window.__boltAU=[];window.__boltAP=[];window.__boltVR=[];}catch(x){}"
                // v1.4.37-beta33 (P3) — THE OWN-COUNTER SIGNATURE: the
                // tag-level media counter the sheet pins on every
                // img/svg/… — the walk's filter guard must NOT mistake
                // Bolt's OWN counter (set by the sheet, exactly this
                // string after Chromium serializes it) for a site's own
                // filter and bail before the ride decision ever runs (the
                // hamburger corpse's second half: every svg carried this
                // exact computed filter and the walk returned at the
                // guard before the IC class could land). A computed filter
                // that equals the signature is BOLT'S; anything else is
                // the site's (the guard keeps skipping those).
                + "var CFLIP='contrast(1.25) hue-rotate(-180deg) invert(1)';"
                // luminance of a css color (mirrors darkProbeJs); null =
                // transparent / too-transparent / unparseable
                + "function lumOf(c){try{if(!c||c==='transparent')return null;"
                + "var m=c.match(/rgba?\\(([\\d.]+)[,\\s]+([\\d.]+)[,\\s]+([\\d.]+)(?:[,/\\s]+([\\d.]+))?\\)/);"
                + "if(!m)return null;var a=m.length>4?parseFloat(m[4]):1;if(a<0.45)return null;"
                + "return (0.2126*parseFloat(m[1])+0.7152*parseFloat(m[2])+0.0722*parseFloat(m[3]))/255;}catch(e){return null;}}"
                // v1.4.26 — THE CONTRAST-AWARE TARGET (the 153-clamp corpse:
                // the the portal-fixture site field report — btn-success/info/warning/
                // danger/teal + badges carried inline rgb(153,153,153) while
                // their mid-luminance grounds inverted to mid: the
                // 153->102 text read 1.5-2.5:1, the broad black-on-black).
                // clampCss now takes the RENDERED ground luminance gl (0..1,
                // null = the default near-black inverted canvas) and picks
                // the SOURCE text luminance so the POST-inversion text reads
                // >=0.75 AND (T+0.05)/(gl+0.05) >= 4.5:1; a ground where even
                // white cannot reach 4.5:1 (gl > 0.183) has NO target —
                // targetOf returns null and the element is PRESERVED by the
                // caller instead of clamped. PURE — probe-pinned in
                // scripts/test_v1426.py.
                + "function targetOf(gl){try{"
                + "var L=(gl===null||gl===undefined||gl<0)?0.05:(gl>1?1:gl);"
                + "var T=4.5*(L+0.05)-0.05;"
                + "if(T<0.75)T=0.75;"
                + "return T>1?null:T;}catch(e){return null}}"
                + "function clampCss(c,gl){try{"
                + "var m=c.match(/rgba?\\(([\\d.]+)[,\\s]+([\\d.]+)[,\\s]+([\\d.]+)(?:[,/\\s]+([\\d.]+))?\\)/);"
                + "if(!m)return null;"
                + "var r=parseFloat(m[1]),g=parseFloat(m[2]),b=parseFloat(m[3]);"
                + "var a=m.length>4?parseFloat(m[4]):1;"
                + "var y=0.2126*r+0.7152*g+0.0722*b;"
                + "if(y<=153)return null;"
                + "var T=targetOf(gl);if(T===null)T=1;"
                + "var ySrc=255*(1-T);"
                + "if(y<=ySrc)return null;"
                + "var f=ySrc/y;r=Math.round(r*f);g=Math.round(g*f);b=Math.round(b*f);"
                + "return a<1?('rgba('+r+','+g+','+b+','+a+')'):('rgb('+r+','+g+','+b+')');"
                + "}catch(e){return null}}"
                // v1.4.25 — THE VISIBLE LIGHT (the faint-glyph corpse): a
                // font-icon glyph pinned dark/mid on a preserved dark ground
                // lifts to THIS, not the old 153 mid-gray raise (the Moodle
                // hamburger read as a faint smudge; 232/255 rides clearly on
                // any dark card). PURE — the constant is the gate probe.
                + "function lightCss(){return 'rgb(232,232,232)';}"
                // v1.4.23 — THE UPWARD CLAMP (the font-icon guarantee half):
                // a glyph PINNED to a dark color (lum < 0.4, y < 102) on a
                // dark ground is lifted to the same 153 mid-gray floor the
                // downward clamp uses — a pinned-dark icon glyph becomes a
                // visible gray instead of vanishing into the dark ground.
                // (v1.4.25: fontFloor itself now lifts to lightCss — the
                // VISIBLE light, not this mid-gray.)
                + "function raiseCss(c){try{"
                + "var m=c.match(/rgba?\\(([\\d.]+)[,\\s]+([\\d.]+)[,\\s]+([\\d.]+)(?:[,/\\s]+([\\d.]+))?\\)/);"
                + "if(!m)return null;"
                + "var r=parseFloat(m[1]),g=parseFloat(m[2]),b=parseFloat(m[3]);"
                + "var a=m.length>4?parseFloat(m[4]):1;"
                + "var y=0.2126*r+0.7152*g+0.0722*b;"
                + "if(y>=102)return null;"
                + "var f=153/y;r=Math.round(r*f);g=Math.round(g*f);b=Math.round(b*f);"
                + "return a<1?('rgba('+r+','+g+','+b+','+a+')'):('rgb('+r+','+g+','+b+')');"
                + "}catch(e){return null}}"
                // v1.4.19 — mark + remember: the inline writes are sticky, so
                // the ORIGINAL inline values are stored on the element and
                // darkClearJs restores them exactly when the inversion lifts
                // v1.4.20 — the store grew: stroke/fill/stroke-width (SVG UI
                // icons), border-width (the thickness bump) and the icon-font
                // text stroke ride the same one-shot save + exact restore
                + "function svSave(el){try{"
                + "if(el.classList.contains(SV))return;"
                + "el.classList.add(SV);"
                + "el.setAttribute('data-boltsv',JSON.stringify({c:el.style.color||null,b:el.style.borderColor||null"
                + ",s:el.style.stroke||null,f:el.style.fill||null,w:el.style.strokeWidth||null"
                + ",W:el.style.borderWidth||null,t:el.style.webkitTextStroke||null}));"
                + "}catch(e){}}"
                // ================= v1.4.23 THE DEFAULT-FLIP CLASSIFIER =================
                // (fresh; v1.4.26: the ANCESTOR ICON SIGNAL is BACK — but as
                // a NAMED-WRAPPER signal inside ridesFlip/iconNamed, not the
                // old uiCtx interactive-context guess). Pure predicates,
                // probe-pinned in scripts/test_v1423.py + test_v1426.py:
                //   smallOf — longest edge in (0, 64]
                //   bannerish — max(w,h)/min(w,h) >= 2.5 (wide strips + tall
                //     spines are content even when small)
                //   photoCtx — an article/main/p/figure ancestor within 6
                //     levels marks photo-classed content
                //   ridesFlip — small AND neither content marker: the element
                //     rides the page inversion (the IC class) BY DEFAULT;
                //     v1.4.26 adds the icon-named self-or-ancestor override
                // (no double quotes in comments — check_dark_js reads them)
                + "function rectMax(el){try{var r=el.getBoundingClientRect();"
                + "return Math.max(r.width,r.height);}catch(e){return 0}}"
                + "function smallOf(el){try{var m=rectMax(el);"
                + "return m>0&&m<=64;}catch(e){return false}}"
                + "function bannerish(el){try{var r=el.getBoundingClientRect();"
                + "var w=r.width,h=r.height;if(w<=0||h<=0)return false;"
                + "var mx=Math.max(w,h),mn=Math.min(w,h);"
                // v1.4.27 — THE IMG BANNER THRESHOLD (the TBS corpse's
                // belt-and-braces half): an IMG is banner-shaped at a 1.5
                // aspect, not the 2.5 the general element rides — a 16:9
                // thumbnail (mx/mn = 1.78) is CONTENT, period, even when
                // it lays out under 64 px on a dense listing; square UI
                // glyphs (1.0) never trip it. Data-URI icons stay square
                // and unchanged.
                + "var th=(el.tagName==='IMG')?1.5:2.5;"
                + "return (mx/mn)>=th;}catch(e){return false}}"
                + "function photoCtx(el){try{var p=el.parentElement,lvl=0;"
                + "while(p&&lvl<6){var t=p.tagName;"
                + "if(t==='ARTICLE'||t==='MAIN'||t==='P'||t==='FIGURE')return true;"
                + "p=p.parentElement;lvl++;}return false;}catch(e){return false}}"
                // v1.4.27 — the REMOTE-IMG CONTENT law (the plain-img half
                // of the TBS belt-and-braces): a REMOTE-URL (http/https) IMG
                // larger than 48 px with NO icon-named ancestor is CONTENT
                // — it un-inverts with the media family and reads original
                // (html x img = 2). The the portal-fixture site's icons are all data:URI
                // squares inside icon-named wrappers — the law cannot touch
                // them; a CDN emoji-sized glyph stays under the 48 floor or
                // keeps its icon-named wrapper, both riding as before
                // (no double quotes in body comments — check_dark_js)
                + "function remoteUrl(el){try{var su='';"
                + "try{su=(el.currentSrc||el.src||'');}catch(x){}"
                + "return su.indexOf('http:')===0||su.indexOf('https:')===0;"
                + "}catch(e){return false}}"
                // v1.4.24 — THE MONOCHROME-GLYPH LAW (the over-keep corpse:
                // small=7 ic=0 ni=0 rescue=0 on auth.meta.com — every small
                // medium classed content). monoOf: SVG paint colors are all
                // grayish (channel spread <= 32) or extreme luminance
                // (dark ink / white knockout); an IMG whose INTRINSIC size
                // is tiny is an icon asset (photos in content ship hundreds
                // of pixels intrinsically). A monochrome small element is a
                // UI glyph — invert it by default (no double quotes in body
                // comments — check_dark_js reads them)
                + "function spreadOf(c){try{"
                + "var m=c.match(/rgba?\\(([\\d.]+)[,\\s]+([\\d.]+)[,\\s]+([\\d.]+)/);"
                + "if(!m)return null;"
                + "var r=parseFloat(m[1]),g=parseFloat(m[2]),b=parseFloat(m[3]);"
                + "return Math.max(r,g,b)-Math.min(r,g,b);}catch(e){return null}}"
                + "function gray(c){try{if(!c||c==='transparent')return false;"
                + "var sp=spreadOf(c);if(sp===null)return false;"
                + "if(sp<=32)return true;var l=lumOf(c);"
                // v1.4.37-beta50 (FIX 1) — THE SATURATION BOUND (the brain's
                // beta50 brief; the YouTube red residue: FB/IG fixed by the
                // beta49 raster split, the YouTube circle STILL pink — the
                // extreme-lum shortcut inside gray() is the residue door: F
                // is hue-APPROXIMATE and #FF0000's luminance 0.213<=0.25
                // read the VIVIDEST red as mono ink, so the inline-svg
                // paint law mono'd the brand glyph and rode it -> #FF9393
                // PINK (verified numerically this round against the live
                // formulas: #FF0000 spread 255 lum 0.213 gray TRUE; the
                // #FFFF00 lum 0.928 leg is the latent twin). THE LAW: the
                // extreme-lum shortcut now requires a SATURATION bound
                // (spread<=64) — near-black ink STILL rides (the TDS navy
                // #040D33 spread 47 lum 0.054, the beta32 hamburger class;
                // #001F3F spread 63), the white knockout (spread 0) and the
                // dark ink (#202124 spread 4) ride through the spread<=32
                // branch untouched, but VIVID saturated colors (#FF0000,
                // #FFFF00, the #CC0000/#002FA7 dark brand class) PRESERVE
                // at face value — the beta47 colorful-never-rides law
                // extended to the paint law. gray()'s only callers are
                // monoOf's SVG paint legs (grep-verified) — the blast
                // radius is the inline-svg mono verdict alone.
                + "return (l!==null)&&sp<=64&&(l<=0.25||l>=0.75);}catch(e){return false}}"
                // v1.4.37-beta27 (P3) — THE PIXEL TRUTH (the Google
                // profile-logo corpse: 'the google profile logo gets
                // inverted… review the inversion for logos png and svg and
                // do it smartly'). monoOf's IMG half guessed by SHAPE and
                // SIZE (a remote avatar at 96x96 intrinsic read 'icon
                // asset'); the truth is the PIXELS: a 24x24 canvas sample
                // measures saturation directly — a COLORFUL image (>= 8%
                // saturated pixels — the Google logo, an avatar photo, an
                // emoji, a brand mark) is NEVER a mono glyph; a
                // grayscale-dominant sample IS. Budgeted (48 samples per
                // walk) and cached per src (window.__boltPixCache) so
                // re-passes and the deferred queue never resample.
                // Tainted canvases (cross-origin without CORS) throw at
                // getImageData — the sampler returns null (UNKNOWN) and
                // the marker fallback decides. (single-quoted JS only —
                // the extractor law)
                + "var PIX_MAX=48;"
                + "function pixMono(el){try{"
                + "var su='';try{su=(el.currentSrc||el.src||'');}catch(x){}"
                + "if(!su)return null;"
                // v1.4.37-beta51 (FIX 1) — THE VECTOR-FIRST SVG LAW (the
                // brain's beta51 brief; the owner's 12-18 19:46-19:50 log:
                // the YouTube favicon intermittently PURPLE again — the
                // 19:49:02 sweep reads mp=231 pixel-mono verdicts on
                // google and the preserved list LOST IMG|dsvg|pr|#EA4335).
                // THE CORPSE: monoOf's IMG ladder runs pixMono BEFORE the
                // svg-data paint-read, and pixMono never skipped SVG — it
                // drawImage-rasterized the SVG-data IMG to a 24x24 canvas
                // (>= 8 percent saturated = colorful else MONO) and CACHED
                // the verdict per-src (__boltPixCache): a flaky raster
                // sample (transparent padding / currentColor / anti-alias
                // at 24 px) returned MONO and OVERRIDED the deterministic
                // paint-read -> the red SVG rode F -> PURPLE; when the
                // sample read colorful — or null at the budget — the
                // paint-read preserved it -> RED — the oscillation, one
                // root: SVG handled as RASTER. THE LAW: the pixel sampler
                // NEVER touches a VECTOR source — pixMono returns null
                // BEFORE the cache read (an svg-data src is never sampled,
                // never cached, never re-decided by pixels); the svg-data
                // paint-read (svgDataMono — the declared paints) plus the
                // inline gray() paint law ARE the SVG authority, determin-
                // istic across walks and states. pixLogo (the remote-.svg
                // 65..384 wordmark band, the beta30/31 dailystar law) is
                // a DIFFERENT sampler for a different class — untouched.
                // (no double quotes in body comments — check_dark_js)
                + "if(su.indexOf('data:image/svg')===0)return null;"
                + "try{if(!window.__boltPixCache)window.__boltPixCache={};"
                + "var pc=window.__boltPixCache;"
                + "if(su in pc){if(pc[su])mark(el,'px','-');return pc[su];}}catch(x){}"
                + "if(cnt.pix>=PIX_MAX)return null;"
                + "try{if(!el.complete||!el.naturalWidth)return null;}catch(x){return null}"
                + "var cv=null;try{cv=document.createElement('canvas');}catch(x){return null}"
                + "var S=24;try{cv.width=S;cv.height=S;}catch(x){return null}"
                + "var cx=null;try{cx=cv.getContext?cv.getContext('2d'):null;}catch(x){return null}"
                + "if(!cx||!cx.getImageData)return null;"
                + "try{cx.drawImage(el,0,0,S,S);}catch(x){return null}"
                + "var d=null;try{d=cx.getImageData(0,0,S,S).data;}catch(x){return null}"
                + "if(!d)return null;"
                + "var sat=0,tot=0;"
                + "for(var i=0;i<d.length;i+=4){"
                + "if(d[i+3]<40)continue;"
                + "tot++;"
                + "var mx=Math.max(d[i],d[i+1],d[i+2]),mn=Math.min(d[i],d[i+1],d[i+2]);"
                + "if(mx-mn>50)sat++;}"
                // a ZERO-VISIBLE-PIXEL sample (an empty/tainted read) is
                // UNKNOWN, never mono — the marker fallback decides
                + "if(tot===0)return null;"
                + "cnt.pix++;"
                + "var v=true;"
                + "if(tot>0&&((sat*100)/tot)>=8)v=false;"
                + "try{window.__boltPixCache[su]=v;}catch(x){}"
                + "if(v)mark(el,'px','-');"
                + "return v;}catch(e){return null}}"
                // v1.4.37-beta52 (FIX 3) — THE CRISP ROLLBACK: svgMedia
                //  (the beta51 crisp scope test) RETIRES with the whole
                //  __boltCR arm — the composited-layer cost bought no crisp
                //  gain (the owner's eye; the 12-19 drop). No behavior rides
                //  this function after the rollback — the pin is gone.
                // v1.4.37-beta29 (P3) — THE CANVAS PIXEL TRUTH (the
                // black-text-stays-black corpse, the canvas half: a
                // canvas-rendered wordmark, a chart with black axis
                // labels, a canvas-drawn heading — every one of them sat
                // under the media counter F^-1 at FACE VALUE, its black
                // ink staying black on the inverted dark page, and the
                // walk had NO canvas leg at all). THE LAW: the same 24x24
                // saturation sample the IMG pixel-truth uses, drawn FROM
                // the live canvas: >= 8 percent saturated pixels = a
                // colorful painted body = content, keep the pixels; a
                // monochrome sample = text-or-glyph class = RIDE the page
                // inversion (the counter never applies). Tainted and
                // blank samples (a webgl surface without a preserved
                // buffer) read UNKNOWN — conservative keep. (no double
                // quotes in body comments — check_dark_js reads them)
                + "function pixCanvas(el){try{"
                + "if(cnt.pix>=PIX_MAX)return null;"
                + "var cv=document.createElement('canvas');var S=24;cv.width=S;cv.height=S;"
                + "var cx=cv.getContext('2d');if(!cx||!cx.getImageData)return null;"
                + "try{cx.drawImage(el,0,0,S,S);}catch(x){return null}"
                + "var d=null;try{d=cx.getImageData(0,0,S,S).data;}catch(x){return null}"
                + "if(!d)return null;"
                + "var sat=0,tot=0;"
                + "for(var i=0;i<d.length;i+=4){"
                + "if(d[i+3]<40)continue;"
                + "tot++;"
                + "var mx=Math.max(d[i],d[i+1],d[i+2]),mn=Math.min(d[i],d[i+1],d[i+2]);"
                + "if(mx-mn>50)sat++;}"
                + "if(tot===0)return null;"
                + "cnt.pix++;"
                + "return ((sat*100)/tot)<8;"
                + "}catch(e){return null}}"
                // v1.4.37-beta30 (P2) — THE LOGO RIDE (the field: in dark mode
                // the black The Daily Star logo hides on the black
                // background — the site's wordmark is a 330x64 black-ink
                // PNG on TRANSPARENT, far beyond the 64 px small-image
                // budget, so the pixel-truth ladder never sampled it and
                // the media counter kept its black ink at face value).
                // THE LAW: a MEDIUM image (longest edge <= 320 px — a
                // wordmark, never a hero photo) whose 24x24 sample is BOTH
                // significantly transparent (>= 25 percent alpha<40 pixels
                // — a B/W PHOTO is fully opaque, a logo is ink on air) AND
                // monochrome among the opaque pixels (< 8 percent
                // saturated — the same bar pixMono rides) is a GLYPH-CLASS
                // wordmark: it RIDES the page inversion like text (the
                // black ink flips to white on the dark page). The
                // transparency discriminator is the honest line between a
                // grayscale wordmark and a black-and-white PHOTO — the
                // photo keeps its pixels, the wordmark rides. Census: lg.
                // (no double quotes in body comments — check_dark_js)
                // v1.4.37-beta31 (P1) — THE LOGO RIDE v2 (the field: the
                // dailystar wordmark STILL hides — logo.svg rendered at
                // 330x64 with a REMOTE src, not data:). THREE gates killed
                // the beta30 law on the real logo: the 320 px budget
                // missed the 330 px wordmark by 10 px, the data:-only
                // sample gate skipped every remote src, and photoish marks
                // a src carrying 'logo' as the photo family. THE v2 LAW:
                // the budget rises to 384 px (a wordmark's world — hero
                // photos start at four digits) and drops the data: gate
                // (a same-origin drawImage samples fine; a cross-origin
                // src taints the canvas, getImageData throws, null rides
                // out honestly); a .svg-src img samples in the 65..512
                // band (vector content is mark-or-illustration — the
                // saturation sample separates them). The sample gates stay
                // the same: transparency + monochrome = the wordmark
                // rides, everything else keeps its pixels.
                + "function pixLogo(el){try{"
                + "var m=rectMax(el);"
                + "var su='';try{su=(el.currentSrc||el.src||'');}catch(x){}"
                + "var svgSrc=false;try{var up=su.split('?')[0].toLowerCase();"
                + "svgSrc=up.length>4&&up.indexOf('.svg')===up.length-4;}catch(x){}"
                + "if(m<=64)return null;"
                + "if(m>512||(m>384&&!svgSrc))return null;"
                + "if(cnt.pix>=PIX_MAX)return null;"
                + "try{if(!el.complete||!el.naturalWidth)return null;}catch(x){return null}"
                + "var cv=document.createElement('canvas');var S=24;"
                + "cv.width=S;cv.height=S;"
                + "var cx=cv.getContext('2d');"
                + "if(!cx||!cx.getImageData)return null;"
                + "try{cx.drawImage(el,0,0,S,S);}catch(x){return null}"
                + "var d=null;try{d=cx.getImageData(0,0,S,S).data;}catch(x){return null}"
                + "if(!d)return null;"
                + "var tot=0,tr=0,sat=0;"
                + "for(var i=0;i<d.length;i+=4){"
                + "if(d[i+3]<40){tr++;continue;}"
                + "tot++;"
                + "var mx=Math.max(d[i],d[i+1],d[i+2]),mn=Math.min(d[i],d[i+1],d[i+2]);"
                + "if(mx-mn>50)sat++;}"
                + "if(tot===0)return null;"
                + "cnt.pix++;cnt.lg++;"
                + "var v=((tr*100)/(tot+tr))>=25&&((sat*100)/tot)<8;"
                + "try{window.__boltPixCache[su+'_logo']=v;}catch(x){}"
                + "return v;}catch(e){return null}}"
                // v1.4.37-beta27 (P3) — THE MARKER FALLBACK: pixels
                // unknowable (tainted canvas, not-yet-decoded beyond the
                // budget) — the src/alt/aria markers name the photo/logo
                // family (googleusercontent avatars, .jpg/.webp bodies,
                // avatar/profile/photo/logo names). A marked image is
                // NEVER a glyph; an unmarked unknown keeps the intrinsic
                // size proxy below (a 24px remote .png arrow still rides).
                // (single-quoted JS only — the extractor law)
                + "function photoish(el){try{"
                + "var su='';try{su=(el.currentSrc||el.src||'');}catch(x){}"
                + "var s=(su||'').toLowerCase();"
                + "if(!s||s.indexOf('data:')===0)return false;"
                + "if(s.indexOf('googleusercontent')>=0)return true;"
                + "if(/\\.(jpe?g|webp)(\\?|$)/.test(s))return true;"
                // v1.4.37-beta47 (FIX 1) — THE COLORFUL-CONTENT MARKERS:
                //  the cricinfo country flags join the photo family — a
                //  flag/country/emoji/sprite URL is CONTENT (a sprite is
                //  the photo-sprite class, flags are its crop), whatever a
                //  tainted canvas cannot prove. The markers ride the SAME
                //  photoish fallback so a marked small img is preserved at
                //  face value even before its decode.
                + "if(s.indexOf('avatar')>=0||s.indexOf('profile')>=0"
                + "||s.indexOf('/photo')>=0||s.indexOf('logo')>=0"
                + "||s.indexOf('flag')>=0||s.indexOf('country')>=0"
                + "||s.indexOf('emoji')>=0||s.indexOf('sprite')>=0)return true;"
                + "try{var a=((el.alt||'')+((el.getAttribute&&el.getAttribute('aria-label'))||'')).toLowerCase();"
                + "if(a.indexOf('logo')>=0||a.indexOf('avatar')>=0||a.indexOf('photo')>=0)return true;}catch(x){}"
                + "return false;}catch(e){return false}}"
                // v1.4.37-beta32 (P5) — THE CHILD-STROKE TRUTH (the
                //  stroke-truth law's sampler: a stroke-drawn svg's ink
                //  lives on the child shapes' STROKES (the dailystar
                //  hamburger's three stroked paths).
                // v1.4.37-beta52 (FIX 1) — THE CHILD-PAINT LAW (the
                //  brain's beta52 brief; the owner's 12-19 log: the
                //  favicon STILL intermittently purple on beta51 — mp=0
                //  md=0 mi=0, every ride svg|inline|sg, so the pixel door
                //  is CLOSED and this is a DIFFERENT door). THE CORPSE:
                //  the child read answered STROKES ONLY — a root-none svg
                //  whose colored paint lives on a child FILL (the
                //  play-button, stroke=none) read childStrokeDark null and
                //  fell to gray(cs.color) = the INHERITED text gray ->
                //  gray TRUE -> rode F -> PURPLE. THE LAW: the child read
                //  is FILLS+STROKES with the beta50 saturation bound — a
                //  VIVID child paint (spread > 64, the beta47 colorful-
                //  never-rides law) answers FALSE (the SVG is CONTENT,
                //  PRESERVED); a DARK child paint (lum < 0.35, spread
                //  <= 64) still answers TRUE (the beta32 dark-ink glyph
                //  rides); a light-inked set answers FALSE (the knockout
                //  class); no painted child at all answers NULL (the
                //  caller falls to gray(cs.color)). The vivid verdict
                //  sets window.__boltVC (the actual vivid paint) so the
                //  caller marks the preserve with the REAL child hex, not
                //  the inherited gray. Bounded (8 painted shapes,
                //  getComputedStyle each). (single-quoted JS only — the
                //  extractor law)
                // v1.4.37-beta53 — THE VERDICT-CAP WIDENING (the brain's
                //  beta53 brief; the owner's 12-19 14:18 log on beta52: the
                //  favicon STILL rode — vr=1, vividride=svg|inline|sg|#D93025
                //  — the beta52 vivid-ride watchdog NAMED the exact door
                //  the verdict's own cap missed; the beta52 handback §6/§8
                //  + probe case 6a predicted the gap). THE CORPSE: the
                //  verdict loop stopped at 8 painted children — the red
                //  play-button is the 9th+ painted child (the mono
                //  circle/rect shapes first), so the loop never reached it
                //  -> dark=true -> rode via sg (the 16-cap watchdog found
                //  it — vr=1). THE LAW: the verdict scan widens 8 -> 32 (>=
                //  the watchdog's 16, margin for deeper icons; bounded 32
                //  getComputedStyle reads, root-none SVGs only —
                //  negligible). The vivid veto already wins after the loop
                //  (if(viv)return false precedes if(dark)return true), so
                //  the widened cap alone closes the door: the vivid 9th
                //  child is now SEEN -> preserved through the cp door with
                //  the REAL vivid hex. The dark verdict stays sticky (a
                //  dark child anywhere in the widened window still rides —
                //  the beta32 hamburger guard); a vivid child beyond the
                //  32nd painted shape still rides (the honest bound — real
                //  favicons do not carry 32 painted shapes before the vivid
                //  part). (single-quoted JS only — the extractor law)
                + "function childPaintDark(el){try{"
                + "try{window.__boltVC=null;}catch(x){}"
                + "var sh=null;try{sh=el.querySelectorAll('path,line,rect,circle,ellipse,polyline,polygon,text');}catch(x){}"
                + "if(!sh||!sh.length)return null;"
                + "var seen=0,viv=null,dark=false;"
                + "for(var i=0;i<sh.length&&seen<32;i++){var c=sh[i];"
                + "var fp=null,sp=null;"
                + "try{var c2=getComputedStyle(c);"
                + "if(c2.fill&&c2.fill!=='none')fp=c2.fill;"
                + "if(c2.stroke&&c2.stroke!=='none')sp=c2.stroke;}catch(x){}"
                + "if(!fp&&!sp)continue;seen++;"
                + "var ps=[];if(fp)ps.push(fp);if(sp)ps.push(sp);"
                + "for(var j=0;j<ps.length;j++){var p1=ps[j];"
                + "var s1=spreadOf(p1);"
                + "if(s1!==null&&s1>64){if(!viv)viv=p1;continue;}"
                + "var l1=lumOf(p1);"
                + "if(l1!==null&&l1<0.35)dark=true;}}"
                + "if(viv){try{window.__boltVC=viv;}catch(x){}return false;}"
                + "if(dark)return true;"
                + "return seen>0?false:null;}catch(e){return null}}"
                // v1.4.37-beta52 (FIX 2) — THE VIVID-RIDE WATCHDOG (the
                //  diag-as-truth half of the child-paint law; the brain's
                //  blind-autopsy fix): the ride marks record the inherited
                //  gray under 825 gray-glyph rides and the first-8 autopsy
                //  cap was BLIND — the favicon's door never surfaced. The
                //  watchdog re-scans the child paints (to 16 — beyond the
                //  verdict's 8 cap) at the element's FIRST ride mark: a
                //  vivid child paint under a RIDING svg is the corpse
                //  signature — cnt.vr counts it, the first 8 ride into
                //  window.__boltVR for the darkAutopsyJs vividride
                //  segment, and the mark records the ACTUAL vivid hex (the
                //  sg ride names the vivid paint, never the inherited
                //  gray). (single-quoted JS only — the extractor law)
                // v1.4.37-beta53 — THE WATCHDOG ALIGNMENT (the beta53
                //  brief's optional half, TAKEN): the watchdog scan
                //  widens 16 -> 32, aligned with the verdict's new cap —
                //  the watchdog's coverage may never fall BELOW the
                //  verdict's (the verdict now preserves any svg with a
                //  vivid child among its first 32 painted children, so the
                //  rides that remain are doors the verdict never consults
                //  — the root-paint legs — and there the watchdog is the
                //  only diag voice; a vivid child beyond its old 16 cap
                //  under such a riding svg would have gone unnamed).
                + "function childVividHex(el){try{"
                + "var sh=null;try{sh=el.querySelectorAll('path,line,rect,circle,ellipse,polyline,polygon,text');}catch(x){}"
                + "if(!sh||!sh.length)return null;"
                + "var seen=0;"
                + "for(var i=0;i<sh.length&&seen<32;i++){var c=sh[i];"
                + "var fp=null,sp=null;"
                + "try{var c2=getComputedStyle(c);"
                + "if(c2.fill&&c2.fill!=='none')fp=c2.fill;"
                + "if(c2.stroke&&c2.stroke!=='none')sp=c2.stroke;}catch(x){}"
                + "if(!fp&&!sp)continue;seen++;"
                + "var ps=[];if(fp)ps.push(fp);if(sp)ps.push(sp);"
                + "for(var j=0;j<ps.length;j++){var p1=ps[j];"
                + "var s1=spreadOf(p1);"
                + "if(s1!==null&&s1>64)return p1;}}"
                + "return null;}catch(e){return null}}"
                // v1.4.37-beta33 (P3) — THE CASE-TRUTH LAW (the
                // golden corpse of the tds hamburger: el.tagName for an
                // SVG-namespace element in an HTML document is the CASE IT
                // WAS WRITTEN IN — lowercase for every real-world page —
                // while every comparison here read ==='SVG' (uppercase), so
                // the ENTIRE svg law family (monoOf's SVG branch, the
                // svgTextDark ride, the child-hairline bump, the walk's
                // media census, the rescue, reEval) was DEAD CODE for
                // lowercase svgs: every svg fell to 'return false' monoOf,
                // never classed IC, kept the media counter-filter at face
                // value — dark-inked icons (the dailystar 3-bar menu)
                // invisible on the inverted dark page. THE LAW: the tag
                // reads through toUpperCase() at every decision point —
                // HTML elements are uppercase already (no change), the
                // svg family finally speaks. (single-quoted JS only)
                // v1.4.37-beta50 (FIX 2) — THE SVG-DATA PAINT-READ + THE
                // AUTOPSY INSTRUMENT (the brain's beta50 brief; the YouTube
                // residue the beta49 raster split left: FB/IG hold their
                // colors now, the YouTube circle STILL pink — it rides the
                // SVG mono path, NOT the raster path). THE BLANKET CORPSE:
                // monoOf's data:image/svg branch returned true
                // unconditionally — a COLORFUL svg-data brand logo rode the
                // hue-APPROXIMATE F through a claim that never looked at
                // the payload. THE LAW: a data: svg payload is ALREADY IN
                // the src string — decode it (base64 via atob, utf8 via
                // decodeURIComponent) and read the DECLARED paints
                // (fill=/stroke=/stop-color= attributes and the fill:/stroke:
                // style form, the first 40 declarations): a declared paint
                // that fails the FIXED gray() law is a VIVID paint — the
                // svg is CONTENT and PRESERVES at face value; every
                // declared paint mono-class (or none declared —
                // currentColor renders black in the img context) is a GLYPH
                // and rides. An unreadable payload returns NULL (UNKNOWN,
                // the __boltDV marker) — ridesFlip preserves and the defer
                // queue re-decides once decoded (the beta49 raster law
                // carried to the svg-data class; mono svg-data glyphs still
                // ride). THE AUTOPSY (the diag-as-truth law): every monoOf
                // true site carries its BRANCH tag (sg = the inline-svg
                // paint law, sd = the svg-data paint-read, px = the pixel
                // truth) into window.__boltMB (the census decomposition
                // mg/md/mp + mi = the named-wrapper rides) and records the
                // first 8 rides / the first 8 NEW-door preserves
                // (window.__boltAU / __boltAP — tag|scheme|branch|hex,
                // privacy-safe: a scheme CLASS and a hex, never a URL) so
                // the next field log names the door the YouTube favicon
                // actually took. The keyword map KC names the hand-written
                // payloads that declare fill=red / fill=navy instead of
                // hex. (single-quoted JS only — the extractor law; the
                // paint regexes hex-escape the quote chars — no literal
                // double quotes anywhere)
                + "var KC={red:[255,0,0],blue:[0,0,255],green:[0,128,0],yellow:[255,255,0],orange:[255,165,0],purple:[128,0,128],magenta:[255,0,255],fuchsia:[255,0,255],cyan:[0,255,255],aqua:[0,255,255],lime:[0,255,0],pink:[255,192,203],navy:[0,0,128],teal:[0,128,128],maroon:[128,0,0],olive:[128,128,0],brown:[165,42,42],gold:[255,215,0],crimson:[220,20,60],tomato:[255,99,71],salmon:[250,128,114],coral:[255,127,80],violet:[238,130,238],indigo:[75,0,130],turquoise:[64,224,208],sienna:[160,82,45],tan:[210,180,140],steelblue:[70,130,180],royalblue:[65,105,225],dodgerblue:[30,144,255],orangered:[255,69,0],deeppink:[255,20,147],hotpink:[255,105,180],firebrick:[178,34,34],darkred:[139,0,0],darkblue:[0,0,139],darkgreen:[0,100,0],chartreuse:[127,255,0],springgreen:[0,255,127],skyblue:[135,206,235],lightblue:[173,216,230],lightgreen:[144,238,144],gray:[128,128,128],grey:[128,128,128],silver:[192,192,192],white:[255,255,255],black:[0,0,0],whitesmoke:[245,245,245],gainsboro:[220,220,220],dimgray:[105,105,105],darkgray:[169,169,169],lightgray:[211,211,211],ivory:[255,255,240],beige:[245,245,220]};"
                + "function cssOf(s){try{"
                + "var m=s.match(/^#([0-9a-f]{3,8})$/i);"
                + "if(m){var h=m[1];"
                + "if(h.length===3)h=h.charAt(0)+h.charAt(0)+h.charAt(1)+h.charAt(1)+h.charAt(2)+h.charAt(2);"
                + "if(h.length===8)h=h.slice(0,6);"
                + "if(h.length!==6)return null;"
                + "return 'rgb('+parseInt(h.slice(0,2),16)+','+parseInt(h.slice(2,4),16)+','+parseInt(h.slice(4,6),16)+')';}"
                + "m=s.match(/^rgba?\\(\\s*([\\d.]+)\\s*(%)?\\s*[, ]\\s*([\\d.]+)\\s*(%)?\\s*[, ]\\s*([\\d.]+)\\s*(%)?/);"
                + "if(m){var q=function(x,p){var w=parseFloat(x);if(p)w=w*2.55;return Math.round(w);};"
                + "return 'rgb('+q(m[1],m[2])+','+q(m[3],m[4])+','+q(m[5],m[6])+')';}"
                + "var k=KC[s];"
                + "if(k)return 'rgb('+k[0]+','+k[1]+','+k[2]+')';"
                + "return null;}catch(e){return null}}"
                + "function hexOf(c){try{"
                + "var m=(''+c).match(/rgba?\\(\\s*([\\d.]+)[\\s,]+([\\d.]+)[\\s,]+([\\d.]+)/);"
                + "if(!m)return '-';"
                + "var f=function(x){var v=Math.round(parseFloat(x));if(v<0)v=0;if(v>255)v=255;"
                + "var s=v.toString(16);if(s.length<2)s='0'+s;return s.toUpperCase();};"
                + "return '#'+f(m[1])+f(m[2])+f(m[3]);}catch(e){return '-'}}"
                + "function schOf(el){try{"
                + "var t=(el.tagName||'').toUpperCase();"
                + "if(t!=='IMG')return 'inline';"
                + "var su='';try{su=(el.currentSrc||el.src||'');}catch(x){}"
                + "if(su.indexOf('data:image/svg')===0)return 'dsvg';"
                + "if(su.indexOf('data:')===0)return 'data';"
                + "return 'http';}catch(e){return '?'}}"
                + "function mark(el,br,hx){try{"
                + "window.__boltMB=br;"
                + "if(!el.__boltAR){el.__boltAR=1;"
                // v1.4.37-beta52 (FIX 2) — THE VIVID-RIDE WATCHDOG: at the
                // element's FIRST ride mark an SVG ride re-scans its child
                // paints (to 16 — the verdict's 8 cap is the gap class):
                // a vivid child paint under a riding svg is the corpse
                // signature — cnt.vr counts it, the first 8 ride into
                // __boltVR for the darkAutopsyJs vividride segment, and
                // the ride mark records the ACTUAL vivid hex (never the
                // inherited gray). IMG rides skip the scan (no children).
                + "if((el.tagName||'').toUpperCase()==='SVG'){"
                + "var vh=childVividHex(el);"
                + "if(vh!==null){hx=hexOf(vh);cnt.vr++;"
                + "if(window.__boltVR&&window.__boltVR.length<8)"
                + "window.__boltVR.push((el.tagName||'?')+'|'+schOf(el)+'|'+br+'|'+hx);}}"
                + "if(window.__boltAU&&window.__boltAU.length<8)"
                + "window.__boltAU.push((el.tagName||'?')+'|'+schOf(el)+'|'+br+'|'+(hx||'-'));}}"
                + "catch(x){}}"
                + "function markP(el,br,hx){try{"
                // v1.4.37-beta55 — THE TRUE-COLOR QUEUE (the lossless-render
                // law): the declared vivid hex rides the element for the
                // composited-pixel diag (darkTcSampleJs); the queue door itself
                // is the small-element verdict consumer (one door, mn===false).
                + "try{if(hx&&hx!=='-'){el.__boltTChx=hx;}}catch(x){}"
                + "if(!el.__boltAPm){el.__boltAPm=1;"
                + "if(window.__boltAP&&window.__boltAP.length<8)"
                + "window.__boltAP.push((el.tagName||'?')+'|'+schOf(el)+'|'+br+'|'+(hx||'-'));}}"
                + "catch(x){}}"
                // v1.4.37-beta55 - THE TRUE-COLOR ARM (TC) - the lossless-render fix law.
                // THE CORPSE (the owner's 12-19 21:55 beta54 log: still off-colour,
                // translucent, now the Play Store icons too): a preserved colourful
                // element renders through F(F^-1(x)) - the media counter F^-1 under the
                // root F - and the round trip is LOSSY for saturated colours: the
                // intermediate hue-rotate pushes a channel out of [0,255], the 8-bit
                // element raster CLAMPS it, and F cannot recover what the clamp
                // destroyed (YouTube #D93025 -> #C04338, IMDb #F5C518 -> #E5B671, Adobe
                // #FA0F00 -> #B84032, Truecaller #0087FF -> #028AEE; mono ink and white
                // are exact). No linear CSS counter avoids the clamp (a merged single
                // matrix clamps the same way). THE LAW: a preserved colourful element
                // renders OUTSIDE the root filter - an UNFILTERED clone in the TOP
                // LAYER (a popover=manual element; the one mechanism that escapes an
                // ancestor filter - measured in the lab: the declared hex exactly, under
                // the full production sheet; a dialog needs showModal, which makes the
                // the page inert, so it is unusable). The clone is position:absolute
                // at the original's DOCUMENT rect (r.left+scrollX/r.top+scrollY —
                // v1.4.37-beta61 THE DOC-ANCHOR: it scrolls WITH the content on the
                // compositor, glued by construction; the fixed-position corpse
                // chased compositor scroll with main-thread JS — the fling jank);
                // the sync doors narrow to INNER scrollers (an 8-level ancestor
                // scan marks rec.inner) + the layout doors (resize, capture 'load',
                // a body childList-only MutationObserver, document.fonts.ready —
                // all rAF-coalesced) + a 400 ms poll that also retires self-moving
                // (animated) originals back to the counter path and rebuilds on an
                // IMG src swap (the pure-CSS residual rides the poll — honest).
                // The original stays hit-testable under opacity:0 (interaction intact).
                // Bounded: IMG + inline SVG only (no foreignObject), 2..640 px a side,
                // at most 24 live clones, 48 queued; video/canvas/iframe keep the
                // counter (a clone cannot carry their frames). Mono media + riders keep
                // the frozen path. Census (the dark icons line): tcb built, tcr
                // retired, tca animated-retired, tcf failed (no popover support /
                // exception), tccap over-cap, tcs syncs; beta61 adds tcm (1=
                // doc-anchor), tcev (IO evictions at the cap), tcl (layout
                // re-syncs where the doc rect moved), tci (inner-scroller
                // records). One shared IntersectionObserver (256 px band)
                // hides non-intersecting clones (no rebuild) and at the 24-cap
                // EVICTS the farthest non-intersecting live clone (re-queue
                // eligible — the over-cap permanent exclusion dies). The
                // teardown handle window.__boltTCKill rides darkClearJs /
                // darkStripJs (the full teardown: listeners + rAF + IO + MO).
                + "function tcQ(el){try{"
                + "if(!el||!el.getBoundingClientRect)return;"
                + "var t=(el.tagName||'').toUpperCase();"
                + "if(t!=='IMG'&&t!=='SVG')return;"
                + "if(el.__boltTCc||el.__boltTCq||el.__boltTCx)return;"
                + "if(el.closest&&el.closest('.__boltTC'))return;"
                + "var Q=window.__boltTCQ;if(!Q)return;"
                + "if(Q.length>=48){cnt.tccap++;return;}"
                + "el.__boltTCq=1;Q.push(el);"
                + "}catch(x){}}"
                + "function tcPos(rec){try{"
                + "var r=rec.el.getBoundingClientRect();"
                // v1.4.37-beta61 — DOCUMENT coordinates (the doc-anchor), a
                // 0.1 px quantize kills float-jitter rewrites, the dirty
                // check writes ONLY on change (the no-op write churn corpse:
                // 4 writes x 24 clones per scroll frame)
                + "var x=Math.round((r.left+window.scrollX)*10)/10;"
                + "var y=Math.round((r.top+window.scrollY)*10)/10;"
                + "var w=Math.round(r.width*10)/10;"
                + "var h=Math.round(r.height*10)/10;"
                + "var s=rec.c.style;var ch=0;"
                + "if(rec.px!==x){s.setProperty('left',x+'px','important');rec.px=x;ch=1;}"
                + "if(rec.py!==y){s.setProperty('top',y+'px','important');rec.py=y;ch=1;}"
                + "if(rec.pw!==w){s.setProperty('width',w+'px','important');rec.pw=w;ch=1;}"
                + "if(rec.ph!==h){s.setProperty('height',h+'px','important');rec.ph=h;ch=1;}"
                + "if(ch)cnt.tcl++;"
                + "}catch(x){}}"
                + "function tcMk(el){try{"
                + "var cs=getComputedStyle(el);"
                + "if(cs.display==='none'||cs.visibility==='hidden')return false;"
                + "var r=el.getBoundingClientRect();"
                + "if(r.width<2||r.height<2||r.width>640||r.height>640)return false;"
                + "var t=(el.tagName||'').toUpperCase();"
                + "var c=document.createElement('div');"
                + "c.className='__boltTC';"
                + "c.setAttribute('popover','manual');"
                + "if(typeof c.showPopover!=='function'){cnt.tcf++;return false;}"
                + "var inner=null;var src='';"
                + "if(t==='IMG'){"
                + "if(!el.complete||!el.naturalWidth)return null;"
                + "src=el.currentSrc||el.src||'';"
                + "if(!src)return false;"
                + "inner=document.createElement('img');"
                + "inner.src=src;"
                + "inner.decoding='async';"
                + "inner.style.width='100%';"
                + "inner.style.height='100%';"
                + "inner.style.objectFit=cs.objectFit||'fill';"
                + "}else{"
                + "if(el.querySelector('foreignObject'))return false;"
                + "inner=el.cloneNode(true);"
                + "var ids=inner.querySelectorAll('[id]');"
                + "for(var i=0;i<ids.length;i++)ids[i].removeAttribute('id');"
                + "if(inner.hasAttribute('id'))inner.removeAttribute('id');"
                + "inner.setAttribute('width',r.width);"
                + "inner.setAttribute('height',r.height);"
                + "inner.removeAttribute('style');"
                + "}"
                + "c.appendChild(inner);"
                + "document.body.appendChild(c);"
                + "c.showPopover();"
                + "el.classList.add('__boltTCH');"
                + "el.__boltTCc=c;"
                // v1.4.37-beta61 — the inner-scan (<=8 ancestor levels,
                // computed overflow auto/scroll + scrollHeight>clientHeight
                // -> rec.inner: the listener path stays for inner-scroller
                // icons — the named trade) + the shared IO observe
                + "var inn=0,anc=0,a=el.parentElement;"
                + "while(a&&anc<8){try{var acs=getComputedStyle(a);"
                + "var ov=acs.overflowY||acs.overflow;"
                + "if((ov==='auto'||ov==='scroll'||ov==='overlay')&&a.scrollHeight>a.clientHeight){inn=1;break;}"
                + "}catch(x){break;}a=a.parentElement;anc++;}"
                + "if(inn)cnt.tci++;"
                + "var rec={el:el,c:c,inner:inn,src:src,anim:0,se:0,lx:0,ly:0,px:null,py:null,pw:null,ph:null};"
                + "window.__boltTCs.push(rec);"
                + "try{if(window.__boltTCio)window.__boltTCio.observe(el);}catch(x){}"
                + "cnt.tcb++;"
                + "tcPos(rec);"
                + "rec.lx=rec.px;rec.ly=rec.py;"
                + "return true;"
                + "}catch(x){cnt.tcf++;return false;}}"
                + "function tcRm(i){try{"
                + "var L=window.__boltTCs;var rec=L[i];"
                // v1.4.37-beta61 — the IO observe stays (the scroll-back
                // re-queue channel; the shared IO disconnects at tcKill)
                + "try{if(window.__boltTCio&&rec.el)window.__boltTCio.observe(rec.el);}catch(x){}"
                + "try{if(typeof rec.c.hidePopover==='function')rec.c.hidePopover();}catch(x){}"
                + "try{rec.c.remove();}catch(x){}"
                + "try{rec.el.classList.remove('__boltTCH');}catch(x){}"
                + "rec.el.__boltTCc=null;"
                + "L.splice(i,1);"
                + "cnt.tcr++;"
                + "}catch(x){}}"
                + "function tcSync(inn){try{"
                // v1.4.37-beta61 — inn=1: the inner-only door (the capture
                // scroll listener calls it for INNER targets only — a
                // document scroll never calls it at all); every other door
                // (resize/load/MO/fonts/tick) syncs ALL
                + "if(!window.__boltDKrun){tcKill();return;}"
                + "var L=window.__boltTCs;if(!L.length)return;"
                + "cnt.tcs++;"
                + "var se=window.__boltTCse||0;"
                + "var mute=!!document.querySelector('dialog[open]');"
                + "if(mute!==window.__boltTCm){window.__boltTCm=mute;"
                + "try{if(mute)document.documentElement.classList.add('__boltTCMute');"
                + "else document.documentElement.classList.remove('__boltTCMute');}catch(x){}}"
                + "for(var i=L.length-1;i>=0;i--){var rec=L[i];var el=rec.el;"
                + "if(inn&&!rec.inner)continue;"
                + "if(!document.documentElement.contains(el)||!document.body.contains(rec.c)){tcRm(i);continue;}"
                + "var cs=getComputedStyle(el);"
                + "if(cs.display==='none'||cs.visibility==='hidden'){tcRm(i);continue;}"
                + "if((el.tagName||'').toUpperCase()==='IMG'&&(el.currentSrc||el.src||'')!==rec.src){tcRm(i);el.__boltTCq=0;tcQ(el);continue;}"
                + "var r=el.getBoundingClientRect();"
                + "if(r.width<1||r.height<1){tcRm(i);continue;}"
                // v1.4.37-beta61 — the anim heuristic on DOCUMENT coords
                // (root 2's corpse: a document fling moves the VIEWPORT
                // rect of a static icon -> false anim++ -> the permanent
                // tca retire; the doc coords only move under GENUINE
                // self-motion)
                + "var x=Math.round((r.left+window.scrollX)*10)/10;"
                + "var y=Math.round((r.top+window.scrollY)*10)/10;"
                + "if(se===rec.se&&(x!==rec.lx||y!==rec.ly)){rec.anim++;}else{rec.anim=0;}"
                + "rec.se=se;rec.lx=x;rec.ly=y;"
                + "if(rec.anim>=3){cnt.tca++;tcRm(i);el.__boltTCx=1;continue;}"
                + "tcPos(rec);"
                + "}"
                + "}catch(x){}}"
                + "function tcBuild(){try{"
                + "if(!window.__boltDKrun)return;"
                + "var Q=window.__boltTCQ;if(!Q)return;"
                + "for(var i=Q.length-1;i>=0;i--){var el=Q[i];"
                + "if(!document.documentElement.contains(el)){el.__boltTCq=0;Q.splice(i,1);continue;}"
                // v1.4.37-beta61 — THE IO EVICTION (the over-cap permanent
                // exclusion corpse: icon-dense pages banned everything past
                // 24 FOREVER — the Play Store grid class): at the cap evict
                // the FARTHEST non-intersecting live clone (tcRm, re-queue
                // eligible via the shared IO — NO tcx); all-24-visible ->
                // defer (the queue holds the newcomer); tccap narrows to
                // queue-full only (tcQ's 48 leg)
                + "if(window.__boltTCs.length>=24){"
                + "if(!tcEvict()){continue;}"
                + "cnt.tcev++;}"
                + "var v=tcMk(el);"
                + "if(v===true||v===false){el.__boltTCq=0;Q.splice(i,1);}"
                + "else{el.__boltTCn=(el.__boltTCn||0)+1;"
                + "if(el.__boltTCn>6){el.__boltTCx=1;el.__boltTCq=0;Q.splice(i,1);}}"
                + "}"
                + "}catch(x){}}"
                + "function tcEvict(){try{"
                + "var L=window.__boltTCs;if(!L.length)return false;"
                + "var best=-1,bd=-1;var vy=window.scrollY+window.innerHeight/2;"
                + "for(var j=0;j<L.length;j++){var rc=L[j];"
                + "if(rc.el.__boltTCv!==0)continue;"
                + "var ry=rc.el.getBoundingClientRect().top+window.scrollY;"
                + "var d=Math.abs(ry-vy);if(d>bd){bd=d;best=j;}}"
                + "if(best<0)return false;"
                + "tcRm(best);"
                + "return true;"
                + "}catch(x){return false;}}"
                + "function tcIOcb(es){try{"
                // v1.4.37-beta61 — the shared IntersectionObserver: hide/show
                // the clone by visibility (NO rebuild, NO retirement); the
                // evicted original that scrolls back in view RE-QUEUES here.
                // CASCADE LAW: the write is a NORMAL inline (never
                // !important) so the sheet's dialog-mute rule
                // html.__boltTCMute .__boltTC{visibility:hidden!important}
                // OUTRANKS it — a clone never floats over a site modal (the
                // beta55 probe caught the important-write corpse pre-push).
                + "for(var j=0;j<es.length;j++){var e=es[j];var el=e.target;"
                + "var vis=e.isIntersecting?1:0;el.__boltTCv=vis;"
                + "var c=el.__boltTCc;"
                + "if(!c){if(vis&&!el.__boltTCq&&!el.__boltTCx)tcQ(el);continue;}"
                + "try{c.style.setProperty('visibility',vis?'visible':'hidden');}catch(x){}}"
                + "}catch(x){}}"
                + "function tcKill(){try{"
                + "var L=window.__boltTCs;"
                + "for(var i=L.length-1;i>=0;i--)tcRm(i);"
                + "var Q=window.__boltTCQ;Q.length=0;"
                + "if(window.__boltTCiv){clearInterval(window.__boltTCiv);window.__boltTCiv=0;}"
                // v1.4.37-beta61 — THE TEARDOWN TRUTH (the listener
                // pile-up corpse: every re-walk stacked another pair on
                // window; the pending rAF leaked; the IO/MO hung)
                + "try{if(window.__boltTCr)cancelAnimationFrame(window.__boltTCr);window.__boltTCr=0;}catch(x){}"
                // v1.4.37-beta64 — the trailing gate's timer dies with the
                // arm too (the teardown truth's own beta64 tail).
                + "try{if(window.__boltTCt){clearTimeout(window.__boltTCt);window.__boltTCt=0;}}catch(x){}"
                + "try{var sls=window.__boltTCsl||[];"
                + "for(var j=0;j<sls.length;j++){window.removeEventListener(sls[j][0],sls[j][1],sls[j][2]);}"
                + "window.__boltTCsl=null;}catch(x){}"
                + "try{if(window.__boltTCio){window.__boltTCio.disconnect();}window.__boltTCio=null;}catch(x){}"
                + "try{if(window.__boltTCmo){window.__boltTCmo.disconnect();}window.__boltTCmo=null;}catch(x){}"
                + "try{document.documentElement.classList.remove('__boltTCMute');}catch(x){}"
                + "window.__boltTCm=false;"
                + "}catch(x){}}"
                + "function tcTick(){try{"
                + "if(!window.__boltDKrun){tcKill();return;}"
                + "if(document.hidden)return;"
                + "tcBuild();"
                + "tcSync();"
                + "if(!window.__boltTCs.length&&!window.__boltTCQ.length&&Date.now()>window.__boltTCend){clearInterval(window.__boltTCiv);window.__boltTCiv=0;}"
                + "}catch(x){}}"
                + "function tcArm(){try{"
                // v1.4.37-beta61 — THE RE-ARM KILL: a previous arm's
                // listeners/IO/MO/rAF die FIRST (tcKill's full teardown —
                // the beta60 corpse stacked another listener pair on every
                // re-walk; the walk re-arms everything anyway)
                + "if(window.__boltTCsl){try{tcKill();}catch(x){}}"
                + "window.__boltTCs=[];window.__boltTCQ=[];window.__boltTCse=0;window.__boltTCm=false;"
                + "window.__boltTCend=Date.now()+15000;"
                + "window.__boltTCKill=tcKill;"
                + "cnt.tcm=1;"
                // v1.4.37-beta61 — the rAF coalescer (the se epoch bumps
                // ONLY through a door — the self-motion detector still
                // rides the 400 ms tick, which never bumps it)
                + "var rq=function(){if(window.__boltTCr)return;"
                + "window.__boltTCr=requestAnimationFrame(function(){window.__boltTCr=0;"
                + "window.__boltTCse=(window.__boltTCse||0)+1;tcSync();});};"
                // v1.4.37-beta64 — THE TRAILING GATE (the streaming
                // throttle's TC half): the body MutationObserver + the
                // fonts/load doors coalesce to ONE sync per ~400 ms
                // window (a token-streaming DOM fired the rAF sync at
                // EVERY frame — 24 clones x getBoundingClientRect per
                // frame); scroll/resize keep the rAF door (the clone
                // glue must stay instant under motion) and the 400 ms
                // tick remains the floor. THE TRAILING PASS ALWAYS
                // LANDS: the timer re-arms on every mutation batch and
                // fires 400 ms after the last one.
                + "var rqT=function(){if(window.__boltTCt)return;"
                + "window.__boltTCt=setTimeout(function(){window.__boltTCt=0;rq();},400);};"
                // THE INNER-ONLY SCROLL DOOR: a document scroll needs NO
                // sync (the clone rides document coordinates — glued by
                // construction); ONLY inner-scroller targets coalesce here
                + "var sl=function(e){try{"
                + "var t=e&&e.target;"
                + "if(!t||t.nodeType!==1||t===document.documentElement||t===document)return;"
                + "rq();}catch(x){}};"
                + "var rl=function(){rq();};"
                // THE LAYOUT DOORS: capture 'load' (late images/ads — the
                // biggest real shifter) + the bounded body MutationObserver
                // (childList+subtree ONLY) + document.fonts.ready (one)
                                + "var ll=function(){rqT();};"   // v1.4.37-beta64: load rides the trailing gate (a late image on a streaming page)
                + "window.addEventListener('scroll',sl,true);"
                + "window.addEventListener('resize',rl,true);"
                + "window.addEventListener('load',ll,true);"
                + "try{var mo=new MutationObserver(function(muts){rqT();});"   // v1.4.37-beta64: the body MO rides the trailing gate
                + "mo.observe(document.body,{childList:true,subtree:true});"
                + "window.__boltTCmo=mo;}catch(x){}"
                + "try{if(document.fonts&&document.fonts.ready)"
                + "document.fonts.ready.then(function(){rqT();});}catch(x){}"   // v1.4.37-beta64: fonts too
                + "window.__boltTCsl=[['scroll',sl,true],['resize',rl,true],['load',ll,true]];"
                // THE SHARED IO (256 px prefetch band): the visibility cull
                // + the re-queue channel + the eviction's candidate marks
                + "try{window.__boltTCio=new IntersectionObserver(tcIOcb,"
                + "{root:null,rootMargin:'256px'});}catch(x){window.__boltTCio=null;}"
                + "window.__boltTCiv=setInterval(tcTick,400);"
                + "}catch(x){}}"
                + "function svgPaintMono(v){try{"
                + "if(!v)return null;"
                + "var s=(''+v).replace(/(^\\s+)|(\\s+$)/g,'').toLowerCase();"
                + "if(!s||s==='none'||s==='inherit'||s==='transparent'||s==='currentcolor'||s==='initial'||s==='unset')return null;"
                + "if(s.indexOf('url(')>=0)return null;"
                + "var cc=cssOf(s);"
                + "if(!cc)return null;"
                + "var g=gray(cc);"
                + "window.__boltVH=hexOf(cc);"
                + "return g;}catch(e){return null}}"
                + "function svgDataMono(su){try{"
                + "var c=su.indexOf(',');"
                + "if(c<14)return null;"
                + "var hdr=su.slice(0,c).toLowerCase();"
                + "var pay=null;"
                // v1.4.37-beta51 (P1b) — THE LENIENT DECODE (the beta51
                // completion the round's own probe caught): the pixel
                // authority for SVG is retired (pixMono skips svg-data
                // — the vector-first law), so the paint-read is the ONLY
                // voice, and beta50's strict atob was STRICTER THAN THE
                // BROWSER: a payload the BROWSER decodes leniently (the
                // url-safe alphabet -/_ , embedded whitespace, missing
                // padding) left the paint-read mute -> the glyph strand-
                // ed preserved (black-on-black, the faint-glyph class).
                // THE LAW: clean the base64 BEFORE atob — translate the
                // url-safe pair, strip every foreign char, drop the
                // impossible %4===1 tail, pad to the length — the paint-
                // read now succeeds exactly where the browser does; what
                // STILL fails is undecodable for the browser too (no
                // pixels either) and preserves honestly at face value.
                + "if(hdr.indexOf('base64')>=0){"
                + "var raw=(''+su.slice(c+1)).replace(/-/g,'+').replace(/_/g,'/');"
                + "raw=raw.replace(/[^A-Za-z0-9+\\/=]/g,'');"
                + "var m4=raw.length%4;"
                + "if(m4===1)raw=raw.slice(0,raw.length-1);"
                + "m4=raw.length%4;"
                + "if(m4===2)raw=raw+'==';else if(m4===3)raw=raw+'=';"
                + "try{pay=atob(raw);}catch(x){return null}}"
                + "else{try{pay=decodeURIComponent(su.slice(c+1));}catch(x){pay=su.slice(c+1);}}"
                + "if(!pay)return null;"
                + "try{window.__boltVH='-';}catch(x){}"
                + "var re1=/(?:fill|stroke|stop-color|color)\\s*=\\s*[\\x22\\x27]([^\\x22\\x27]+)[\\x22\\x27]/g;"
                + "var re2=/(?:fill|stroke|stop-color|color)\\s*:\\s*([^;\\}\\x22\\x27>]+)/g;"
                + "var m=null,dec=0;"
                + "while((m=re1.exec(pay))!==null){if(dec>=40)break;dec++;"
                + "var r1=svgPaintMono(m[1]);"
                + "if(r1===false)return false;}"
                + "while((m=re2.exec(pay))!==null){if(dec>=40)break;dec++;"
                + "var r2=svgPaintMono(m[1]);"
                + "if(r2===false)return false;}"
                + "return true;}catch(e){return null}}"
                + "function monoOf(el,cs){try{var t=(el.tagName||'').toUpperCase();"
                // v1.4.37-beta32 (P5) — THE STROKE-TRUTH LAW (the field:
                // the 3 bar menu in tds on the top right is not visible
                // at all or very thin in dark mode). THE CORPSE: a
                // stroke-drawn icon (the dailystar hamburger: a 20x14 svg,
                // root fill=none stroke=none, THREE paths each carrying
                // stroke #040D33) hides its ink in the CHILD STROKES —
                // the root's computed paint reads none/none and the
                // verdict fell to gray(cs.color), the INHERITED text
                // color, which has nothing to do with the ink the icon
                // actually paints. When that inherited color missed the
                // mono test the icon rode as CONTENT (the media counter
                // F^-1 held its dark strokes at face value) — dark navy
                // strokes on the inverted dark page, invisible. THE LAW:
                // when the ROOT paints nothing, the CHILD strokes speak:
                // up to 8 path/line/rect/circle descendants' computed
                // stroke luminance — ANY dark ink (lum < 0.35) says
                // GLYPH (mono true, rides the page inversion like text).
                // (no double quotes in body comments — check_dark_js)
                // (single-quoted JS only — the extractor law)
                + "if(t==='SVG'){var f=(cs.fill&&cs.fill!=='none')?cs.fill:null;"
                + "var s=(cs.stroke&&cs.stroke!=='none')?cs.stroke:null;"
                + "if(!f&&!s){"
                // v1.4.37-beta52 (FIX 1) — the root-none fallback consults
                // the child FILLS+STROKES BEFORE gray(cs.color) (the
                // beta52 law): a vivid child fill PRESERVES through the cp
                // door (the autopsy names the REAL vivid hex), a dark
                // child fill/stroke rides, and only the no-painted-child
                // class falls to the inherited gray.
                + "var cdk=childPaintDark(el);"
                + "if(cdk!==null){if(cdk){mark(el,'sg','-');}"
                + "else{var vch=null;try{vch=window.__boltVC;}catch(x){}"
                + "if(vch){markP(el,'cp',hexOf(vch));}}"
                + "return cdk;}"
                + "var gc=gray(cs.color);"
                + "if(gc){mark(el,'sg',hexOf(cs.color));}"
                + "else{markP(el,'gv',hexOf(cs.color));}"
                + "return gc;}"
                // v1.4.37-beta54 — THE UNIVERSAL VIVID-CHILD VETO (the
                //  brain's beta54 brief, MAINTAINER 8e7df56; the owner's
                //  12-19 17:22 beta53 log: the YouTube inline favicon STILL
                //  rode — vr=1 + vividride=svg|inline|sg|#D93025 — while the
                //  IMG-data-svg half now preserved (IMG|dsvg|pr|#EA4335),
                //  and IMDb yellow went off too. THE CORPSE: the ROOT-PAINT
                //  legs decide to ride on gray(root fill/stroke) WITHOUT
                //  consulting child paints — only the root-none leg calls
                //  childPaintDark — so a gray/dark ROOT fill with a vivid
                //  red child rode via the root-fill leg (the beta53
                //  handback's own probe case 6a pinned exactly this
                //  other-door rider; the 32-cap widening widened only the
                //  root-none door). THE LAW: when a root-paint leg would
                //  ride (gray true), consult childVividHex first — a vivid
                //  child paint ANYWHERE makes the SVG CONTENT (the beta47
                //  colorful-never-rides law, now universal): PRESERVE
                //  through the cp door with the REAL vivid hex; a
                //  no-vivid-child svg proceeds unchanged (the navy
                //  hamburger, the white knockout, the dark ink still ride).
                //  Bounded: childVividHex only at the ride decision (32
                //  getComputedStyle reads; root-none SVGs are never
                //  double-scanned — they return before these legs).
                //  (single-quoted JS only — the extractor law)
                + "if(f&&!s){var g1=gray(f);"
                + "if(g1){var vc1=childVividHex(el);"
                + "if(vc1){markP(el,'cp',hexOf(vc1));return false;}"
                + "mark(el,'sg',hexOf(f));}"
                + "else{markP(el,'gv',hexOf(f));}"
                + "return g1;}"
                // v1.4.37-beta54 (leg 2) — the same universal veto on
                //  the root-STROKE leg: a gray root stroke under a vivid
                //  child preserves through cp with the vivid hex; the
                //  no-vivid class rides unchanged (the beta32 navy
                //  hamburger class rides through this leg today).
                + "if(!f&&s){var g2=gray(s);"
                + "if(g2){var vc2=childVividHex(el);"
                + "if(vc2){markP(el,'cp',hexOf(vc2));return false;}"
                + "mark(el,'sg',hexOf(s));}"
                + "else{markP(el,'gv',hexOf(s));}"
                + "return g2;}"
                // v1.4.37-beta54 (leg 3) — the same universal veto on
                //  the BOTH-paints leg (fill + stroke both gray): the
                //  vivid child still preserves; the no-vivid class rides
                //  unchanged.
                + "var g3a=gray(f);var g3b=gray(s);"
                + "if(g3a&&g3b){var vc3=childVividHex(el);"
                + "if(vc3){markP(el,'cp',hexOf(vc3));return false;}"
                + "mark(el,'sg',hexOf(f));}"
                + "else{markP(el,'gv',hexOf(g3a?s:f));}"
                + "return g3a&&g3b;}"
                + "try{if(t==='IMG'){"
                // v1.4.37-beta27 (P3) — THE PIXEL-FIRST LADDER, TRI-STATE:
                // true = KNOWN mono (rides), false = KNOWN colorful/photo
                // (content, never rides), null = UNKNOWN (undecoded —
                // pixMono had nothing to sample and the intrinsic proxy
                // cannot speak yet); ridesFlip falls back to the v1.4.24
                // default-flip for the UNKNOWN half (the deferred
                // re-evaluation + the rescue pass own the truth once the
                // pixels land — a dark glyph never waits uncovered).
                + "var su='';try{su=(el.currentSrc||el.src||'');}catch(x){}"
                + "var pm=pixMono(el);"
                + "if(pm!==null)return pm;"
                // v1.4.37-beta49 — THE RASTER-DATA SPLIT (the brain's
                // brief; the 12-18 field log's brand-logo corpse: google
                // search favicons are raster data:URI PNGs — a YouTube
                // red circle read PINK, the FB white-f read BLACK-on-blue,
                // the IG gradient off. THE CORPSE: this branch treated
                // EVERY data: URI as a CLEAR glyph — a raster data: that
                // pixMono could not sample (undecoded at walk time, or the
                // PIX_MAX=48 budget) got a STRONG mono verdict, rode the
                // root inversion F, and the defer gate's !rides leg never
                // re-decided it — permanently inverted (the log's own
                // signature: small=3064 mono=2073 pix=0 unk=1). F is
                // hue-APPROXIMATE (invert(1) hue-rotate(180deg)
                // contrast(0.9) sends #FF0000->#FF9393 PINK,
                // #FFFFFF->#000000, #1877F2->#3DA0FF — verified
                // numerically this round): colorful content must NEVER
                // ride it (the beta47 tainted-preserve law) — the raster
                // data: class is the hole beta47 left. THE LAW: only
                // data:image/svg KEEPS the mono claim (a vector glyph is
                // mono-class; the SVG paint law also speaks); a raster
                // data: the pixels could not answer returns NULL
                // (UNKNOWN) + the __boltDR marker — ridesFlip's unknown
                // leg PRESERVES at face value and the defer queue re-
                // decides once the sampler can speak (pixMono samples the
                // clean same-origin raster: colorful->false stays
                // preserved; mono->true rides then). (no double quotes
                // in body comments — the extractor law)
                + "if(su.indexOf('data:image/svg')===0){"
                + "var gm=svgDataMono(su);"
                + "if(gm===true){mark(el,'sd',window.__boltVH||'-');return true;}"
                + "if(gm===false){markP(el,'pr',window.__boltVH||'-');return false;}"
                + "try{el.__boltDV=1;}catch(x){}"
                + "return null;}"
                + "if(su.indexOf('data:')===0){try{el.__boltDR=1;}catch(x){}return null;}"
                // v1.4.37-beta47 (FIX 1) — THE TAINTED-PRESERVE LAW (the
                //  cricinfo country-flags corpse: colorful content must
                //  NEVER ride the inversion): the v1.4.24 intrinsic-size
                //  proxy is RETIRED from the mono claim — a country flag
                //  is intrinsically tiny (24x16 class) and the proxy read
                //  every tainted flag as an icon asset, so the ride
                //  inverted its colors. THE NEW LADDER: pixels decide when
                //  they can (pixMono); the CLEAR signals survive the
                //  unknown (a data: URI inline asset rides as a glyph; the
                //  photoish markers name content the other way); everything
                //  else unknowable (tainted cross-origin, undecoded, the
                //  sampler budget) PRESERVES at face value — the deferred
                //  queue re-decides honestly once the pixels land (a mono
                //  glyph rides then; a colorful photo stays) and the
                //  rescue pass still lifts DARK same-origin glyphs. Census:
                //  flg (marker preserves) + unk (unknown preserves), both
                //  deduped per element through the __boltSc census marker.
                // v1.4.37-beta55 — the flags preserve joins the TC queue (the
                // brief's cp/gv/pr/flg list: the flags preserve reaches the ONE
                // queue door through its false verdict — the >640 px photo class
                // stays on the counter).
                + "if(photoish(el)){try{if(el.__boltSc&&!el.__boltFG){el.__boltFG=1;cnt.flg++;}}catch(x){}return false;}"
                // the UNKNOWN stays tri-state (null): ridesFlip's unknown
                // leg owns the preserve decision (the named-wrapper ride +
                // the unk census) — a STRONG false here would kill the
                // clear-glyph survivors (the beta47 probe caught exactly
                // that: the named wrapper rides through mn===null).
                + "return null;}}catch(x){}"
                + "return false;}catch(e){return false}}"
                // v1.4.37-beta29 (P3) — THE SVG-TEXT RIDE (the
                // black-text-stays-black corpse, the svg half: a wordmark
                // or heading drawn as SVG <text>/<tspan> glyphs sat under
                // the media counter F^-1 at FACE VALUE — its black ink
                // stayed black on the inverted dark page, whatever its
                // size, because the >64px content veto fired before any
                // glyph test ever ran). THE LAW: an SVG whose text nodes
                // PAINT DARK (computed fill luminance < 0.45 — the ink
                // color, read from the node own fill then the svg root
                // when the node inherits) is GLYPH CLASS, not photo class:
                // it rides the page inversion like text, at any size —
                // the black ink flips to white exactly the way the page
                // own text does. Light-filled svg text keeps the counter
                // (already readable on the dark ground); budgeted (<= 8
                // text nodes per svg, <= 64 svgs per walk).
                + "var SVT_MAX=64;var svtN=0;"
                + "function svgTextDark(el){try{"
                + "if(svtN>=SVT_MAX)return false;"
                + "var ts=el.querySelectorAll?el.querySelectorAll('text,tspan,textPath'):null;"
                + "if(!ts||!ts.length)return false;"
                + "var seen=0;"
                + "for(var i=0;i<ts.length;i++){var t=ts[i];"
                + "var tx='';try{tx=(t.textContent||'');}catch(x){}"
                + "if(!tx||!tx.trim())continue;"
                + "seen++;if(seen>=8)break;"
                + "var f=null;"
                + "try{var c2=getComputedStyle(t);f=(c2.fill&&c2.fill!=='none')?c2.fill:c2.color;}catch(x){}"
                + "if(!f){try{var c3=getComputedStyle(el);f=(c3.fill&&c3.fill!=='none')?c3.fill:c3.color;}catch(x){}}"
                + "var l=lumOf(f);"
                + "if(l!==null&&l<0.45){svtN++;return true;}"
                + "svtN++;}"
                + "return false;}catch(e){return false}}"
                // ridesFlip — v1.4.24: the content veto (bannerish or
                // photoCtx) only holds for COLORFUL media; a monochrome
                // small glyph inverts by default wherever it sits.
                // v1.4.26 — THE ANCESTOR ICON SIGNAL + THE RECT LAWS: a
                // laid-out BIG element (>64 px) is content, period; a
                // laid-out small element rides when the v1.4.24 law says so
                // OR an icon-named wrapper (self or <=6 ancestors — the
                // div.sidebar_icon / div.line_icon of the the portal-fixture site) sits
                // behind it, DETERMINISTICALLY, independent of decode
                // timing; a 0-rect element (undecoded / not yet laid out /
                // d-none at this width) lets the ANCESTOR signal alone
                // decide — photoCtx (pure DOM ancestry) still guards
                // article/figure contexts.
                // v1.4.37-beta27 (P3) — THE COLORFUL-NEVER-RIDES LAW (the
                // logo round: 'review the inversion for logos png and svg
                // and to do it smartly'): a laid-out small IMG/SVG that is
                // NOT monochrome (per the pixel truth or the SVG paint
                // law) is CONTENT — a brand logo, an avatar, an emoji
                // keeps its pixels on the dark ground, whatever its shape
                // or wrapper. The old law let a COLORFUL un-vetoed glyph
                // ride (the square googleusercontent avatar had no
                // bannerish and no photoCtx — it inverted). Mono stays the
                // ride's one and only ticket (the v1.4.24 law).
                // v1.4.37-beta27 (P3) — THE TRI-STATE LADDER, revised
                // (the v1427 probe's named-wrapper law): the STRONG
                // verdicts — a sampled pixel truth, a photo/logo marker —
                // decide content outright (false = never rides); mono
                // rides. The WEAK unknowns (a big-intrinsic undecoded
                // image, an unsampleable remote) ride the v1.4.24
                // default-flip with the ANCESTOR ICON SIGNAL intact —
                // the v1.4.26 law (the named wrapper beats the weak
                // intrinsic proxy; a 200px-intrinsic 56px glyph is a
                // 2x-density icon asset, not a photo).
                + "function ridesFlip(el){try{"
                // v1.4.37-beta33 (P3) — THE CASE-TRUTH LAW: t0 rides
                // toUpperCase() (the svg family is lowercase in HTML
                // documents — see monoOf's comment; the svgTextDark leg
                // finally runs for real pages)
                + "var t0=(el.tagName||'').toUpperCase();"
                // v1.4.37-beta29 (P3) — THE TEXT-TRUTH LADDER, ahead of the
                // size veto: (a) THE SVG-TEXT RIDE — a dark-inked svg
                // wordmark is glyph class, whatever its size;
                // (b) THE CANVAS PIXEL TRUTH — a monochrome canvas
                // (sampled) is glyph class, whatever its size. Both legs
                // answer BEFORE the >64px content veto, which used to be
                // an unconditional death sentence for every text-bearing
                // svg and every canvas in the media counter.
                + "var t0=el.tagName;"
                + "if(t0==='SVG'&&svgTextDark(el)){cnt.svt++;return true;}"
                + "if(t0==='CANVAS'){var cm=pixCanvas(el);if(cm===true)cnt.cvx++;return cm===true;}"
                + "var m=rectMax(el);"
                + "if(m>64)return false;"
                + "var named=iconNamed(el);"
                // v1.4.27 — the remote-img content veto rides BETWEEN the
                // big-element law and the small-element ride law: remote
                // URL + over 48 px + no icon-named ancestor = a thumbnail,
                // not a glyph (the data:URI/icon-named icons never match)
                + "if(m>48&&el.tagName==='IMG'&&!named&&remoteUrl(el))return false;"
                + "if(m>0){"
                + "var mn=null;"
                + "try{mn=monoOf(el,getComputedStyle(el));}catch(x){mn=null;}"
                // v1.4.37-beta55 — THE TRUE-COLOR QUEUE DOOR (one door for the
                // whole preserve family): a SMALL (<=64 px) media the paint /
                // pixel ladder calls NOT-mono is CONTENT preserved at face
                // value — cp / gv / pr / the pixel-colorful / flg / dur all
                // land here — and the lossy counter is its only render path;
                // tcQ queues it for the unfiltered top-layer clone (the
                // clone arm bounds itself: size, cap, popover support).
                + "if(mn===false){tcQ(el);return false;}"
                + "if(mn===true)return true;"
                // v1.4.37-beta47 (FIX 1) — THE UNKNOWN-PRESERVE (the flags
                //  law's decision half): an UNKNOWN pixel verdict (tainted
                //  cross-origin, undecoded, the sampler budget) PRESERVES at
                //  face value — the v1.4.24 default-flip for unknowns is
                //  RETIRED (the bannerish/photoCtx ride-defaults it served
                //  are subsumed: EVERY unknown now preserves). The NAMED
                //  icon wrapper stays the one clear-glyph signal that rides
                //  — a wrapper that NAMES itself an icon owns the verdict,
                //  deterministically, independent of decode timing.
                + "if(named){try{if(el.__boltSc&&!el.__boltMI){el.__boltMI=1;cnt.mi++;}}catch(x){}return true;}"
                + "try{if(el.__boltSc&&!el.__boltUK){el.__boltUK=1;cnt.unk++;}}catch(x){}tcQ(el);"
                // v1.4.37-beta49 — THE RASTER-DATA UNKNOWN BUCKET (dur):
                // a preserved raster data: unknown counts its own census
                // class (latched per element through __boltDU, beside
                // unk/flg) so the next field log decomposes the google
                // favicon decisions — dur names the brand-logo class the
                // beta49 law preserved, and pix rises beside it as the
                // deferred re-decide samples them.
                // v1.4.37-beta55 — the raster-data unknown (dur: a data: PNG
                // brand logo the sampler cannot read yet) reaches the ONE queue
                // door through the unknown-preserve leg — the Play Store icon class.
                + "try{if(el.__boltDR&&!el.__boltDU){el.__boltDU=1;cnt.dur++;}}catch(x){}"
                + "return false;}"
                + "return named&&!photoCtx(el);"
                + "}catch(e){return false}}"
                // v1.4.20 — the icon-font detector: glyphs drawn by an icon
                // FONT ride the text-color floors; the matcher only decides
                // whether the glyph-thickening / raise is safe to apply
                // (never on body text)
                + "function iconFont(cs){try{"
                + "var f=cs.fontFamily||'';"
                + "return /icon|glyph|awesome|feather|typicon|octicon|remix|dashicons|icomoon/i.test(f);"
                + "}catch(e){return false}}"
                // v1.4.20 — THE THICKNESS RESOLVER (pure; probe-pinned): a
                // low-contrast UI stroke thinner than 1.5 px is bumped to
                // 2 px so it reads clearly after the inversion; anything
                // else keeps the site-drawn width
                + "function bumpW(px){try{"
                + "var w=parseFloat(px);"
                + "if(!(w>0)||w>=1.5)return null;"
                + "return '2px';}catch(e){return null}}"
                // v1.4.19 — the stroke floor application: ONLY text color and
                // border colors (the thin-strokes/icons/text surfaces),
                // never backgrounds, never the media family. v1.4.20 added
                // the thickness bump + the icon-font glyph stroke.
                // v1.4.25 — THE RIDE LAW: an icon-font glyph element RIDES
                // the page inversion like text (dark flips to light; a
                // pinned light glyph flips to dark exactly like text does)
                // — never clamped to the faint 153 gray. The clamp only
                // touches NON-icon-font text/pseudo colors.
                + "function strokeFloor(el,cs,gl){try{"
                + "var l=lumOf(cs.color);"
                + "var fontIc=iconFont(cs);"
                + "if(l!==null&&l>0.8){"
                + "var nc=fontIc?null:clampCss(cs.color,gl);"
                + "if(nc){svSave(el);el.style.color=nc;}"
                + "if(fontIc){try{svSave(el);el.style.webkitTextStroke='0.45px currentColor';}catch(x){}}}"
                + "if(parseFloat(cs.borderTopWidth)>0||parseFloat(cs.borderBottomWidth)>0"
                + "||parseFloat(cs.borderLeftWidth)>0||parseFloat(cs.borderRightWidth)>0){"
                + "var bl=lumOf(cs.borderTopColor);"
                + "if(bl!==null&&bl>0.8){var nb=clampCss(cs.borderTopColor,gl);"
                + "if(nb){svSave(el);el.style.borderColor=nb;"
                // v1.4.37-beta30 (P3) — THE BORDER TRUTH: the width bump RETIRES
                // (the field: thedailystar shows a weird dark border — every pinned
                // border doubled to 2 px read as a heavy frame). The COLOR clamp
                // already carries the contrast after inversion; the site's own
                // geometry (1 px hairlines and all) is never rewritten again. The
                // svSave restore field W stays (old pins still restore honestly).
                + "}}}"
                + "}catch(e){}}"
                // v1.4.23 — THE ICON CLAMP (the media half of the stroke
                // floor, freshly named): a RIDING icon (IC-classed small
                // media) with a LIGHT stroke or fill would invert into
                // near-black on the dark ground — clamp it down to the 0.6
                // floor BEFORE the flip (clampCss), and bump a hairline
                // (< 1.5 px) stroke to 2 px. All writes ride svSave (exact
                // restore). The class itself is added by the walk (the
                // default-flip decision); this is only the visibility kit.
                + "function iconClamp(el,cs,gl){try{"
                + "var st=cs.stroke,fl=cs.fill;"
                + "var sl=(st&&st!=='none')?lumOf(st):null;"
                + "var fll=(fl&&fl!=='none')?lumOf(fl):null;"
                + "if(sl!==null&&sl>0.8){var ns=clampCss(st,gl);"
                + "if(ns){svSave(el);el.style.stroke=ns;}}"
                + "if(fll!==null&&fll>0.8){var nf=clampCss(fl,gl);"
                + "if(nf){svSave(el);el.style.fill=nf;}}"
                + "var sw=parseFloat(cs.strokeWidth)||0;"
                + "if(sw>0&&sw<1.5&&(sl!==null||fll!==null)){"
                + "svSave(el);try{el.style.strokeWidth='2';}catch(x){}}"
                // v1.4.37-beta32 (P5) — THE CHILD-HAIRLINE BUMP (the
                // very-thin half of the hamburger report): the width
                // bump above reads the ROOT's stroke width — a
                // stroke-drawn icon carries its widths on the CHILD
                // shapes (attribute-set), so a hairline 0.5-1px child
                // stroke NEVER got the 2px clarity bump. The walk bumps
                // hairline CHILD strokes on a stroke-drawn svg the same
                // way (bounded: 8 shapes, svSave per shape so the clear
                // restores the attribute-erased property honestly).
                + "if(sl===null&&fll===null&&(el.tagName||'').toUpperCase()==='SVG'){"
                + "try{var chs=el.querySelectorAll('path,line,polyline,polygon,rect,circle');"
                + "var nb=0;"
                + "for(var ci=0;ci<chs.length&&nb<8;ci++){var cc=chs[ci];"
                + "var ccs=null;try{ccs=getComputedStyle(cc);}catch(x){}"
                + "if(!ccs)continue;"
                + "var cst=null;try{cst=(ccs.stroke&&ccs.stroke!=='none')?ccs.stroke:null;}catch(x){}"
                + "if(!cst)continue;"
                + "var cw=parseFloat(ccs.strokeWidth)||0;"
                + "if(cw>0&&cw<1.5){svSave(cc);try{cc.style.strokeWidth='2';}catch(x){}nb++;}"
                + "}}catch(x){}}"
                + "}catch(e){}}"
                // v1.4.20 — THE PSEUDO FLOOR (bounded): ::before/::after
                // glyph icons that set their OWN light color invert into
                // near-black like every other thin stroke — a generated
                // rule keyed on a numeric data attribute clamps them (the
                // inv===1 half). v1.4.23 adds the RAISE half: a pseudo glyph
                // of an ICON-FONT element pinned DARK inside a preserved
                // dark subtree (inv===0) gets lifted through the same rule
                // channel. v1.4.25 — THE RIDE + LIGHT LAW (the faint FA
                // hamburger corpse): an ICON-FONT pseudo glyph RIDES the
                // inversion like text — the inv===1 clamp SKIPS it (no
                // faint 153 gray) — and the inv===0 lift goes to the
                // VISIBLE light (232) with !important specificity so any
                // site-pinned dark/mid glyph color loses. Only LEAVES are
                // probed, lookups capped (600) and rules capped (150).
                + "var psLook=0,psN=0;"
                + "function psRule(r){try{"
                + "var s=document.getElementById('bolt-psfl');"
                + "if(!s){s=document.createElement('style');s.id='bolt-psfl';"
                + "(document.head||document.documentElement).appendChild(s);}"
                + "s.textContent+=r;}catch(e){}}"
                + "function pseudoFloor(el,cs,inv,gl){try{"
                + "if(psLook>=600||psN>=150||el.children.length>0)return;"
                + "psLook++;"
                + "var pb=null;try{pb=getComputedStyle(el,'::before');}catch(x){}"
                + "if(pb&&pb.content&&pb.content!=='none'&&pb.content!=='normal'"
                + "&&pb.color&&pb.color!==cs.color){"
                + "var pl=lumOf(pb.color);"
                + "if(inv===1){"
                // v1.4.25 — the RIDE law: icon-font pseudos are never
                // clamped to the faint gray (they ride: dark->light)
                + "if(!iconFont(cs)&&pl!==null&&pl>0.8){var nc=clampCss(pb.color,gl);"
                + "if(nc){psN++;var k=el.getAttribute('data-boltpb');"
                + "if(!k){k=''+psN;el.setAttribute('data-boltpb',k);}"
                + "psRule('[data-boltpb='+k+']::before{color:'+nc+'}');}}}"
                + "else if(inv===0&&iconFont(cs)&&pl!==null&&pl<0.55){"
                + "psN++;var k2=el.getAttribute('data-boltpb');"
                + "if(!k2){k2=''+psN;el.setAttribute('data-boltpb',k2);}"
                + "psRule('[data-boltpb='+k2+']::before{color:'+lightCss()+'!important}');}}"
                + "var pa=null;try{pa=getComputedStyle(el,'::after');}catch(x){}"
                + "if(pa&&pa.content&&pa.content!=='none'&&pa.content!=='normal'"
                + "&&pa.color&&pa.color!==cs.color){"
                + "var al=lumOf(pa.color);"
                + "if(inv===1){"
                + "if(!iconFont(cs)&&al!==null&&al>0.8){var na=clampCss(pa.color,gl);"
                + "if(na){psN++;var j=el.getAttribute('data-boltpa');"
                + "if(!j){j=''+psN;el.setAttribute('data-boltpa',j);}"
                + "psRule('[data-boltpa='+j+']::after{color:'+na+'}');}}}"
                + "else if(inv===0&&iconFont(cs)&&al!==null&&al<0.55){"
                + "psN++;var j2=el.getAttribute('data-boltpa');"
                + "if(!j2){j2=''+psN;el.setAttribute('data-boltpa',j2);}"
                + "psRule('[data-boltpa='+j2+']::after{color:'+lightCss()+'!important}');}}"
                + "}catch(e){}}"
                // v1.4.23 — THE FONT-ICON RAISE (the element half of the
                // guarantee), v1.4.25 — THE VISIBLE LIGHT + WIDER NET (the
                // Moodle FA hamburger corpse: a fa-bars glyph pinned to a
                // MID gray on a preserved dark header sat there faint — the
                // old raise only caught lum < 0.25 and lifted to a 153
                // mid-gray besides). The net now catches any glyph below
                // 0.55 luminance on the preserved dark side and lifts to
                // the VISIBLE light (232). Under the inversion a dark
                // glyph flips light by itself — the floor never fires on
                // the inverted side; body text never matches iconFont.
                + "function fontFloor(el,cs){try{"
                + "if(!iconFont(cs))return;"
                + "var l=lumOf(cs.color);"
                + "if(l!==null&&l<0.55){svSave(el);el.style.color=lightCss();"
                + "cnt.fi++;}"
                + "}catch(e){}}"
                // v1.4.23 — the media family law with the DEFAULT-FLIP: a
                // small IMG/SVG that RIDES the flip is NOT media — it
                // carries the IC class and inverts with the page (a dark
                // hamburger glyph flips to light on the dark ground).
                // Content media (bigger than 64 px, banner-shaped, or
                // photo-classed AND colorful — v1.4.24: a monochrome small
                // glyph inverts even in photo context) keeps the
                // un-inverted media family.
                + "function isMedia(el){var t=(el.tagName||'').toUpperCase();"
                + "if((t==='IMG'||t==='SVG'||t==='CANVAS')&&ridesFlip(el))return false;"
                + "return t==='IMG'||t==='VIDEO'||t==='PICTURE'||t==='CANVAS'||t==='SVG'"
                + "||t==='IFRAME'||t==='EMBED'||t==='OBJECT'||el.getAttribute('role')==='img';}"
                // the per-element decision; inv = current filter parity of
                // the subtree this element paints into (1 = inverted once).
                // v1.4.26 — gl rides the walk: the RENDERED luminance of the
                // nearest SOLID background under this element (el's own bg
                // renders at el's parity, else the ancestor's gl rides on);
                // null = unknown (the clamp's default near-black canvas).
                // parityEl(el, inv, gl)
                + "function parityEl(el,inv,gl){"
                + "var t=(el.tagName||'').toUpperCase();var rides=false;"
                // v1.4.23 — the census small count: every IMG/SVG whose
                // longest edge lands in (0, 64] is counted, then the
                // default-flip decides its class; v1.4.24 adds the mono
                // count (the over-keep census field)
                + "if(t==='IMG'||t==='SVG'||t==='CANVAS'){try{"
                + "if(t!=='CANVAS'&&smallOf(el)){cnt.small++;el.__boltSc=1;"
                // v1.4.37-beta50 — THE MONO CENSUS DECOMPOSITION: the
                // census reads monoOf's own branch tag (window.__boltMB —
                // set at every true site: sg = the inline-svg paint law,
                // sd = the svg-data paint-read, px = the pixel truth) so
                // mg+md+mp decomposes the mono bucket exactly and the
                // next field log names the door the verdicts actually take.
                + "try{window.__boltMB=null;"
                + "var mv=monoOf(el,getComputedStyle(el));"
                + "var mb=null;try{mb=window.__boltMB;}catch(x){}"
                + "if(mv){cnt.mono++;"
                + "if(mb==='sg')cnt.mg++;"
                + "else if(mb==='sd')cnt.md++;"
                + "else if(mb==='px')cnt.mp++;}}catch(x){}"
                + "rides=ridesFlip(el);}"
                + "else if(t==='CANVAS'){rides=ridesFlip(el);}"
                // v1.4.37-beta30 (P2) — THE LOGO RIDE: a medium wordmark that samples
                // transparent+mono rides the inversion (IC class) like the small
                // glyphs do — the black-on-transparent logo no longer vanishes.
                + "else if(t==='IMG'){try{"
                + "var lg=pixLogo(el);"
                + "if(lg===true){rides=true;el.classList.add(IC);cnt.ic++;}}"
                + "catch(x){}}}catch(x){}}"
                // v1.4.26 — THE DEFERRED RE-EVALUATION QUEUE (the one-shot
                // race killer): an IMG/SVG that stayed non-riding while it
                // had NO rect / was !complete / had no naturalWidth yet is
                // DEFERRED with a one-shot load listener — the walk never
                // leaves a first-pass content verdict frozen on an image
                // that decodes later (the portal-fixture hamburger corpse: a 24x24
                // data:URI at 0-rect in the hydrating SPA came out media
                // and stayed black on the inverted header while the eight
                // 48x48 sidebar glyphs rode). Delayed re-passes (~1 s, ~3 s)
                // and resize/orientationchange (the d-lg-none class flips
                // with the viewport) sweep the queue again; reEval guards
                // on __boltDKrun so a pulled inversion never re-classes
                + "try{if((t==='IMG'||t==='SVG')&&!rides"
                + "&&!(el.classList&&el.classList.contains(IC))"
                // v1.4.37-beta49 — THE RASTER-DATA DEFER LEG: a raster
                // data: UNKNOWN (the __boltDR class — pixMono could not
                // answer: undecoded OR the sampler budget) is queued
                // REGARDLESS of decode state, so the ~1s/~3s re-passes
                // re-sample it once the budget resets (a mono data: glyph
                // must never strand preserved; a colorful one keeps its
                // pixels — the pixCache holds the answered verdicts, so
                // the queue never churns).
                // v1.4.37-beta50 — THE SVG-DATA DEFER LEG: an svg-data
                // UNKNOWN (the __boltDV class — the payload was unreadable;
                // atob/uri failed) is queued beside the raster-data class
                // so the ~1s/~3s re-passes re-decide it once decoded (a
                // mono svg-data glyph must never strand preserved either).
                + "&&((t==='IMG'&&(el.__boltDR||el.__boltDV))||rectMax(el)===0||(t==='IMG'&&(!el.complete||el.naturalWidth===0)))){"
                + "defer.push(el);"
                + "if(t==='IMG'){el.addEventListener('load',function(){reEval(el);});}}}catch(x){}"
                + "if(!rides&&isMedia(el)){"
                // v1.4.37-beta52 (FIX 3) — THE CRISP ROLLBACK: the
                //  beta51 __boltCR walk pin RETIRES (the whole measured
                //  experiment — the owner dropped the blur ask; the
                //  composited-layer memory cost on the 3GB device bought
                //  no crisp gain). This block is now empty by design.
                // v1.4.37-beta26 (P2) — THE COUNTER-RESTORE PIN: a media
                // leaf whose ancestor chain carries TWO counters (its
                // incoming parity is ODD — html x NI x DK, the light-tile-
                // inside-a-photo-card shape) must KEEP its own media
                // counter: every CSS exemption above (. __boltNI img, .
                // __boltDK img, picture img) assumes ONE counter and
                // zeroes it, leaving THREE total — the x-ray thumbnail.
                // The MC class restores it (4 = even = original pixels).
                // A media leaf under ONE counter (parity even) keeps the
                // exemptions (2 = original); under none, the base rule
                // (html x img = 2 = original). Photos never invert,
                // whatever the chain above.
                + "try{if(inv===1&&inCounter(el)){el.classList.add(MC);cnt.mc++;}}catch(x){}"
                + "return inv;}"
                // an IC-pinned element is a LEAF like media: the walk never
                // adds DK on top of the IC filter (one class, one meaning)
                + "try{if(el.classList&&el.classList.contains(IC))return inv;}catch(x){}"
                // v1.4.37-beta26 (P2) — THE COUNTER-TRUTH PARITY (the
                // news-thumbnail corpse's parity-walk half): the NI pin
                // pass ran BEFORE this walk, and an element carrying
                // .__boltNI already owns a counter — its whole subtree
                // paints at FACE VALUE (html x NI = even). No DK may
                // stack on top (html x NI x DK = ODD — a dark chip on a
                // photo card read x-ray), the inverted-side floors do not
                // apply (the subtree is not inverted), and the children
                // recurse at parity 0: the old walk never knew a counter
                // sat above and pinned DK on every designed-dark child
                // of every photo card.
                + "try{if(el.classList&&el.classList.contains(NI)){"
                + "var chN=el.children;"
                + "for(var iN=0;iN<chN.length;iN++){if(n>=3500)break;"
                + "parityEl(chN[iN],0,gl);}return 0;}}catch(x){}"
                // v1.4.37-beta44 (FIX B) — THE INLINE-COUNTER TOGGLE (the
                // recursion half of the inline-counter vision): an
                // UNCLASSED inline-bg element contributes its counter to
                // its subtree — the children recurse at the TOGGLED
                // parity (html x inline = even above them, so a media leaf
                // under it alone rides face-value via the exemption, and a
                // second counter above pins the MC restore exactly as the
                // class flavors do). A classed element (NI or DK) counts
                // once through its class — the clause stays out of the
                // way so no double toggle ever lands.
                + "try{if(inlineBg(el)&&!(el.classList&&el.classList.contains(NI))"
                + "&&!(el.classList&&el.classList.contains(DK))){"
                + "var chB=el.children;var pb=1-inv;"
                + "for(var iB=0;iB<chB.length;iB++){if(n>=3500)break;"
                + "parityEl(chB[iB],pb,gl);}return pb;}}catch(x){}"
                + "var cs;try{cs=getComputedStyle(el);}catch(x){return inv;}"
                + "try{if(iconFont(cs))cnt.fi++;}catch(x){}"
                + "try{if(cs.filter&&cs.filter!=='none'&&cs.filter!==CFLIP)return inv;}catch(x){}"   // never clobber a site's own filter (Bolt's own tag counter — CFLIP — passes: the ride owns it)
                + "var want=inv;"
                + "try{var bi=cs.backgroundImage;"
                + "if(bi&&bi.indexOf('url(')>=0){want=0;"        // photo ground keeps its overlays
                + "}else{var l=lumOf(cs.backgroundColor);"
                + "if(l!==null){"
                + "var tl=null;try{tl=lumOf(cs.color);}catch(x){}"
                // v1.4.26 — THE CONTRAST-AWARE PRESERVE (the black-on-black
                // corpse, the the portal-fixture site round): a SOLID background in
                // [0.18, 0.80] whose own/inherited text is LIGHT (>0.7) is a
                // DESIGNED colored chip — Bootstrap btn-success/info/
                // warning/danger/teal + badges on this portal: colored
                // ground, white text — and it is PRESERVED (DK) exactly like
                // the btn-primary/dark/purple path that read fine; only
                // near-white grounds (>0.80) still invert. The old
                // <=0.35-else-invert law flipped these mid grounds to mid
                // and the 153-clamped text read 1.5-2.5:1 on them. The dark
                // ground law (<=0.35) keeps the v1.4.24 baseline; so does
                // mid-ground + dark text (no light text to protect)
                + "if(l<=0.35){want=0;}"
                + "else if(tl!==null&&tl>0.7&&l<=0.80){want=0;cnt.keep++;}"
                + "else{want=1;}}}}catch(x){}"
                + "if(want!==inv){try{el.classList.add(DK);n++;}catch(x){}inv=want;}"
                // v1.4.26 — the rendered ground under el's OWN box and its
                // children: el's solid bg (if any) renders at el's parity,
                // else the incoming gl rides on (unknown grounds stay null)
                + "var myGl=gl;"
                + "try{var bl2=lumOf(cs.backgroundColor);"
                + "if(bl2!==null)myGl=(inv===1)?(1-bl2):bl2;}catch(x){}"
                // v1.4.26 — THE TEXT LAW (the clamp's preserve half): on the
                // inverted side, LIGHT text over a ground where NO target
                // reaches 4.5:1 (a mid-luminance inverted ground) is
                // PRESERVED (DK) — its designed light text rides the mid
                // ground un-inverted, which beats every clamp the old law
                // could write (the 102-gray-on-mid corpse). Own-solid-ground
                // elements never come here with a mid ground (the preserve
                // band above already caught them); IC/media leaves never do
                + "if(inv===1){try{"
                + "var tl2=lumOf(cs.color);"
                + "if(tl2!==null&&tl2>0.8&&!iconFont(cs)&&targetOf(myGl)===null"
                + "&&lumOf(cs.backgroundColor)===null){"
                + "el.classList.add(DK);n++;inv=0;cnt.keep++;}}catch(x){}}"
                // a subtree that STAYS INVERTED gets the stroke floor
                + "if(inv===1){try{strokeFloor(el,cs,myGl);}catch(x){}}"
                // v1.4.23 — THE DEFAULT-FLIP DECISION: the riding element
                // takes the IC class (both parities — inside a preserved
                // dark subtree it is a harmless no-op); the clamp kit runs
                // only on the inverted side (the glyphs were drawn for a
                // light ground there)
                + "if(rides){try{el.classList.add(IC);cnt.ic++;}catch(x){}"
                + "if(inv===1){try{iconClamp(el,cs,myGl);}catch(x){}}}"
                + "if(inv===1){try{pseudoFloor(el,cs,1,myGl);}catch(x){}}"
                + "else{try{fontFloor(el,cs);}catch(x){}"
                + "try{pseudoFloor(el,cs,0,myGl);}catch(x){}}"
                + "var ch=el.children;"
                + "for(var i2=0;i2<ch.length;i2++){if(n>=3500)break;parityEl(ch[i2],inv,myGl);}"
                + "return inv;}"
                // one element through BOTH passes (the observer path);
                // v1.3.93 — the starting parity is the ANCESTOR parity
                // v1.4.37-beta26 (P2) — THE COUNTER-TRUTH PARITY: a
                // .__boltNI ancestor counter-inverts its subtree exactly
                // like a .__boltDK one — the late/observer path must
                // toggle on BOTH or every late element under a photo
                // card computes the wrong starting parity
                + "function ancInv(e){var inv=1;try{var p=e.parentElement;"
                + "while(p&&p!==document.body){var tb=0;"
                + "if(p.classList&&(p.classList.contains(DK)||p.classList.contains(NI)))tb=1;"
                + "else if(inlineBg(p))tb=1;"
                + "if(tb)inv=1-inv;"
                + "p=p.parentElement;}}catch(x){}return inv;}"
                // v1.4.23 — the background-icon half stays: a SMALL element
                // whose OWN tag is interactive (button/a/label/summary/
                // header/nav, role=button) or icon-named carries a CSS
                // background-image glyph — it rides the IC class too (the
                // NI pin would otherwise un-invert it into dark-on-dark).
                // v1.4.26 — THE ANCESTOR ICON SIGNAL: iconNamed ALSO walks
                // the parent chain (<= 6 levels) for the same
                // icon|menu|toggle|nav|... class/id pattern — the portal-fixture
                // portal's div.sidebar_icon (the hamburger's wrapper) and
                // div.line_icon (the mini toggle) both match, so an
                // UNCLASSED img inside them rides the inversion
                // DETERMINISTICALLY, independent of decode timing (probe:
                // an unclassed <img> inside <div class=sidebar_icon> gets
                // IC; no double quotes in body comments)
                + "var ICON_RE=/(^|[^a-z])(icon|menu|hamburger|burger|nav|toggle|chevron|arrow|close|cancel|gear|search)([^a-z]|$)/i;"
                + "function iconNamedEl(e){try{"
                + "var cn=e.className;"
                + "if(cn&&cn.baseVal!==undefined)cn=cn.baseVal;"
                + "var s=((cn||'')+' '+(e.id||''));"
                + "return ICON_RE.test(s);}catch(x){return false}}"
                + "function iconNamed(el){try{"
                + "if(iconNamedEl(el))return true;"
                + "var p=el.parentElement,lvl=0;"
                + "while(p&&lvl<6){if(iconNamedEl(p))return true;"
                + "p=p.parentElement;lvl++;}"
                + "return false;}catch(e){return false}}"
                + "function bgUiIcon(el){try{"
                + "var r=el.getBoundingClientRect();"
                + "var m=Math.max(r.width,r.height);"
                + "if(!(m>0&&m<=64))return false;"
                + "if(iconNamed(el))return true;"
                + "var t=el.tagName;"
                + "if(t==='BUTTON'||t==='A'||t==='LABEL'||t==='SUMMARY'||t==='HEADER'||t==='NAV')return true;"
                + "if(el.getAttribute&&el.getAttribute('role')==='button')return true;"
                + "return false;}catch(e){return false}}"
                // v1.4.37-beta24 (P2) — THE PSEUDO-BG LAW: a photo set
                // as a ::before/::after background (the daily-star
                // thumbnail shape) never matched the element-level scan —
                // the pseudo's pixels inverted while the element's own
                // background read none. The class on the ELEMENT covers
                // its pseudos (filters inherit down).
                // v1.4.37-beta26 (P2) — THE COUNTER-TRUTH PARITY (the
                // news-thumbnail corpse, the THIRD odd-count round): the
                // pin used to stack .__boltNI on EVERY bg-url element,
                // INCLUDING ones already inside a counter-inverted
                // container — a photo tile inside a photo card (the news
                // masonry shape) got TWO counter filters under the html
                // inversion and its pixels read as x-ray negatives
                // (html x NI x NI = ODD), and the beta24 media exemptions
                // (.__boltNI img {filter:none}) only ever assumed ONE
                // counter above. THE LAW: a counter never stacks on a
                // counter — an element already inside a .__boltNI or
                // .__boltDK subtree paints at FACE VALUE (html x one
                // counter = even); its own bg photo and its text keep
                // their designed pixels, so NO pin is needed. This is the
                // v1.4.27 picture>img law, generalized to the CHAIN: the
                // count that matters is the whole ancestor counter total,
                // not any single link.
                // v1.4.37-beta44 (FIX B) — THE INLINE-COUNTER VISION (the
                // dhakatribune homepage-thumbnail corpse: SOME thumbnails
                // read as x-ray negatives while the article page's images
                // stay clean). THE ROOT: the sheet pins a counter on the
                // inline-style bg-url family through its ATTRIBUTE
                // selectors — CSS-level, UNCONDITIONAL — but the walk's
                // counter vision only ever saw the NI/DK CLASSES.
                // An inline-style tile nested inside a class-countered
                // card (where the counter-truth law rightly blocks the
                // NI pin) therefore carried a counter NO parity code could
                // see: the chain computed even while the sheet stacked it
                // odd (html x NI x inline = 3), the MC pin never fired
                // (inCounter said no counter), and the lazy img froze
                // whatever wrong parity it had (reEval re-ran the rides
                // only). THE LAW: inlineBg mirrors the sheet's two exact
                // attribute substrings — an element whose RAW style text
                // carries the inline bg-url IS a counter source for the
                // walk: inCounter sees it, ancInv toggles it, the parityEl
                // recursion toggles its children, and each element counts
                // ONCE (class OR inline — a NI-pinned inline element is
                // one counter, not two). (no double quotes in body
                // comments — check_dark_js reads them)
                + "function inlineBg(el){try{var s=null;"
                + "if(el.getAttribute)s=el.getAttribute('style');"
                + "if(!s)return false;s=String(s);"
                + "return s.indexOf('background-image:url(')>=0"
                + "||s.indexOf('background-image: url(')>=0;"
                + "}catch(x){return false}}"
                + "function inCounter(e){try{var p=e.parentElement,lvl=0;"
                + "while(p&&p.nodeType===1&&lvl<64){"
                + "if(p.classList&&(p.classList.contains(NI)||p.classList.contains(DK)))return true;"
                + "if(inlineBg(p))return true;"
                + "p=p.parentElement;lvl++;}return false;}catch(x){return false}}"
                + "function bgUrlEl(e){try{var cs=getComputedStyle(e);"
                + "if(cs.backgroundImage&&cs.backgroundImage.indexOf('url(')>=0)return true;"
                + "var pb=getComputedStyle(e,'::before').backgroundImage;"
                + "if(pb&&pb.indexOf('url(')>=0)return true;"
                + "var pa=getComputedStyle(e,'::after').backgroundImage;"
                + "return !!(pa&&pa.indexOf('url(')>=0);}catch(x){return false}}"
                + "function both(e){try{"
                // v1.4.37-beta55 — the TRUE-COLOR subtree is the engine's own: the
                // walk never classes it (the first probe run cloned the clones
                // — 24 deep until the cap — and could floor a clone's glyphs).
                + "if(e&&e.closest){try{if(e.closest('.__boltTC'))return;}catch(x){}}"
                // v1.4.37-beta29 (P3) — THE CLIP-TEXT RIDE (the observer
                // path shares the law): a background-image element whose
                // background is CLIPPED TO TEXT paints its gradient AS THE
                // GLYPHS — the NI counter would render them at face value
                // (dark wordmark glyphs stuck dark on the dark page); the
                // IC ride flips them with the page like every text.
                + "if(bgUrlEl(e)&&!inCounter(e)){"
                + "if(clipTextEl(e)){e.classList.add(IC);n++;cnt.ic++;cnt.clip++;}"
                + "else{e.classList.add(NI);n++;cnt.ni++;"
                + "if(bgUiIcon(e)){e.classList.add(IC);cnt.ic++;}}}}catch(x){}"
                // v1.4.37-beta20 (P4): late-added form fields get their
                // island in the observer sweep too (SPA login dialogs)
                + "try{if(e.tagName)inputFix(e);}catch(x){}"
                + "parityEl(e,ancInv(e),null);}"
                + "var all=document.body?document.body.querySelectorAll('*'):[];"
                + "var i=0;"
                + "function pinEl(e){try{"
                // v1.4.37-beta26 (P2) — THE COUNTER-TRUTH PARITY: the
                // inCounter guard (a counter never stacks on a counter —
                // see the note at both()); a bg-url element inside an
                // already-counter-inverted subtree paints at face value
                // already, its photo needs NO second counter
                // v1.4.37-beta29 (P3) — THE CLIP-TEXT RIDE: the same law on
                // the chunked walk's pin — a background-image element whose
                // background is CLIPPED TO TEXT paints its gradient AS THE
                // GLYPHS; the NI counter would park them at face value
                // (dark wordmark glyphs staying dark on the dark page);
                // the IC ride flips them with the page like every text.
                + "if(bgUrlEl(e)&&!inCounter(e)){"
                + "if(clipTextEl(e)){e.classList.add(IC);n++;cnt.ic++;cnt.clip++;}"
                + "else{e.classList.add(NI);n++;cnt.ni++;"
                + "if(bgUiIcon(e)){e.classList.add(IC);cnt.ic++;}}}}catch(x){}}"
                // v1.4.37-beta29 (P3) — THE CLIP-TEXT DETECTOR (pure):
                // computed -webkit-background-clip / backgroundclip = text
                + "function clipTextEl(e){try{"
                + "var cs=getComputedStyle(e);"
                + "var c1=(cs.webkitBackgroundClip||''),c2=(cs.backgroundClip||'');"
                + "return c1==='text'||c2==='text';}catch(x){return false}}"
                // ================= v1.4.37-beta20 (P4) THE INPUT ISLAND PASS =================
                // (bounded, runs once after the walk + in the observer
                // sweep for late fields): every TEXT-bearing form field gets
                // the island (the typing layers read computed colors, not
                // filtered pixels — see the INPUT ISLAND LAW in
                // darkFallbackCss). v1.4.37-beta24 (P2) — THE SMART PAIR:
                // the field's own EFFECTIVE GROUND LUMINANCE picks the
                // typing pair — a LIGHT ground pins __boltL (dark text), a
                // DARK ground pins __boltD (white text); NO ground is ever
                // forced. An opaque field reads its own computed
                // backgroundColor (the counter-invert lands it at face
                // value); a transparent field walks up to the nearest
                // opaque ancestor and rides its INVERTED luminance (the
                // html inversion darkens a light page — the field shows
                // dark, so the text goes white).
                + "var ifDone=0;"
                + "function isTextField(el){try{var t=el.tagName;"
                + "if(t==='TEXTAREA'||t==='SELECT')return true;"
                + "if(t!=='INPUT')return false;"
                + "var ty=(el.getAttribute('type')||'text').toLowerCase();"
                + "return ty==='text'||ty==='search'||ty==='email'||ty==='password'"
                + "||ty==='tel'||ty==='url'||ty==='number'||ty==='date'"
                + "||ty==='datetime-local'||ty==='month'||ty==='time'||ty==='week';"
                + "}catch(x){return false}}"
                // THE GROUND WALK: returns the field's effective ground
                // luminance. own=true -> the element's own opaque bg;
                // own=false -> the nearest opaque ancestor's bg INVERTED
                // (the html-level inversion it shows through).
                + "function groundLum(el){try{"
                + "var e=el, hops=0;"
                + "while(e&&e.nodeType===1&&hops<12){hops++;"
                + "var cs=getComputedStyle(e);"
                + "var l=lumOf(cs.backgroundColor);"
                + "if(l!==null){return {lum:l,own:(e===el)};}"
                + "e=e.parentElement;}"
                + "return null;}catch(x){return null}}"
                + "function inputFix(el){try{"
                + "if(!isTextField(el))return;"
                + "var first=!el.classList.contains(IF);"
                + "if(first){el.classList.add(IF);ifDone++;"
                + "cnt.ifield=(cnt.ifield||0)+1;}"
                + "var g=groundLum(el);"
                + "if(g){var lum=g.own?g.lum:(1-g.lum);"
                + "var dark=(lum<0.5);"
                + "if(dark){el.classList.add('__boltD');"
                + "el.classList.remove('__boltL');}"
                + "else{el.classList.add('__boltL');"
                + "el.classList.remove('__boltD');}"
                // the census counts FIRST decisions only (the pair
                // re-evaluates on every pass; the counters do not)
                + "if(first){if(dark)cnt.idark=(cnt.idark||0)+1;"
                + "else cnt.ilight=(cnt.ilight||0)+1;}}"
                + "}catch(x){}}"
                + "function inputPass(){try{"
                + "if(!document.body)return;"
                + "var fs=document.body.querySelectorAll('input,textarea,select');"
                + "for(var j=0;j<fs.length&&j<400;j++)inputFix(fs[j]);"
                + "}catch(x){}}"
                // ================= v1.4.23 THE CONTRAST RESCUE =================
                // (bounded, runs ONCE after the walk): small media that
                // stayed UN-INVERTED (content-marked, or background-image
                // icons the pin left NI) and is DARK-ON-DARK gets the IC
                // class so the glyph flips light. SVG reads fill/stroke
                // luminance; a same-origin IMG is canvas-sampled (8x8,
                // alpha-gated mean — cross-origin throws and keeps its
                // pixels). Candidate cap 240, rescue cap 80, canvas cap 40.
                + "var rCand=0,rSave=0,rCanvas=0;"
                // v1.4.37-beta32 (P5) — darkSvgEl rides the stroke-truth
                // law too: a root that paints nothing but whose CHILD
                // strokes are dark IS a dark-drawn icon (the old verdict
                // read none/none -> not dark -> the rescue NEVER fired
                // for stroke-drawn icons — the dailystar hamburger had
                // no second chance when the walk's mono leg missed it).
                + "function darkSvgEl(el){try{var cs=getComputedStyle(el);"
                + "var f=(cs.fill&&cs.fill!=='none')?lumOf(cs.fill):null;"
                + "var s=(cs.stroke&&cs.stroke!=='none')?lumOf(cs.stroke):null;"
                // v1.4.37-beta52 (FIX 1) — the child read is now FILLS+
                // STROKES (childPaintDark): a DARK child fill also answers
                // dark (a dark-filled icon the walk missed gets rescued
                // too) and a VIVID child fill answers NOT-dark (a colorful
                // svg is never rescue-inverted — the beta47 law).
                // v1.4.37-beta54 — THE RESCUE-DOOR VETO (the hands'
                //  addition to the brief's wiring list, with evidence:
                //  darkSvgEl's ROOT-PAINT half answered dark on the root
                //  fill/stroke alone — no child consult — so a svg the
                //  walk now preserves through the universal veto would be
                //  RE-ridden by rescuePass at its sweep; the beta54 probe
                //  case 1e measured the class RED on the beta53 tree — a
                //  saturated-dark root (spread>64: the walk gv-preserves)
                //  with a vivid child got rescue-inverted over it,
                //  cnt.rescue=1). THE LAW: the rescue's dark verdict
                //  consults childVividHex too — a vivid child NEVER
                //  rescue-inverts (the beta47 law at the rescue door); a
                //  no-vivid-child dark svg still rescues (the beta29
                //  stroke-drawn icon's second chance unchanged). Bounded:
                //  the veto only when the root-paint half says dark (32
                //  getComputedStyle reads).
                + "if(f===null&&s===null){"
                + "var cdk=childPaintDark(el);"
                + "if(cdk!==null)return cdk;}"
                + "var rdt=(f!==null&&f<0.2)||(s!==null&&s<0.2);"
                + "if(rdt){var vcr=childVividHex(el);if(vcr)return false;}"
                + "return rdt;}catch(e){return false}}"
                + "function darkImgEl(el){"
                + "if(rCanvas>=40)return false;rCanvas++;"
                + "try{var cv=document.createElement('canvas');cv.width=8;cv.height=8;"
                + "var cx=cv.getContext('2d');cx.drawImage(el,0,0,8,8);"
                + "var d=cx.getImageData(0,0,8,8).data;"
                + "var rs=0,gs=0,bs=0,px=0;"
                + "for(var q=0;q<d.length;q+=4){if(d[q+3]<128)continue;rs+=d[q];gs+=d[q+1];bs+=d[q+2];px++;}"
                + "if(!px)return false;"
                + "return (0.2126*rs+0.7152*gs+0.0722*bs)/px/255<0.2;}catch(e){return false}}"
                + "function rescuePass(){try{"
                + "if(!document.body)return;"
                + "var cand=document.body.querySelectorAll('img,svg');"
                + "for(var j=0;j<cand.length&&rCand<240&&rSave<80;j++){"
                + "var el=cand[j];rCand++;"
                + "try{"
                + "if(el.classList&&el.classList.contains(IC))continue;"
                + "var t=(el.tagName||'').toUpperCase();"
                + "if(t!=='IMG'&&t!=='SVG')continue;"
                + "if(!smallOf(el))continue;"
                + "var dark=(t==='SVG')?darkSvgEl(el):darkImgEl(el);"
                + "if(dark){el.classList.add(IC);cnt.ic++;cnt.rescue++;rSave++;}"
                + "}catch(x){}}"
                + "}catch(x){}}"
                // v1.4.26 — THE DEFERRED RE-EVALUATION (the race killer's
                // sweep): reEval re-runs the census counts + ridesFlip on a
                // deferred element and classes it IC when it NOW passes;
                // rePass sweeps the whole queue. The __boltDKrun guard means
                // a pulled inversion never re-classes anything; census.late
                // counts the late ICs for the field read-back
                + "var defer=[];"
                + "function reEval(el){try{"
                + "if(!window.__boltDKrun)return;"
                + "if(!el||!el.classList)return;"
                + "if(el.classList.contains(IC))return;"
                + "var t=(el.tagName||'').toUpperCase();"
                + "if(t!=='IMG'&&t!=='SVG')return;"
                // v1.4.26: the recount is guarded by the walk's own counted
                // marker — an element the census already saw at the walk
                // never counts twice (the double-count corpse the v1.4.23
                // gate's own mock caught)
                + "try{if(smallOf(el)&&!el.__boltSc){cnt.small++;el.__boltSc=1;"
                + "try{window.__boltMB=null;"
                + "var mv=monoOf(el,getComputedStyle(el));"
                + "var mb=null;try{mb=window.__boltMB;}catch(x){}"
                + "if(mv){cnt.mono++;"
                + "if(mb==='sg')cnt.mg++;"
                + "else if(mb==='sd')cnt.md++;"
                + "else if(mb==='px')cnt.mp++;}}catch(x){}}}catch(x){}"
                + "try{if(ridesFlip(el)){el.classList.add(IC);cnt.ic++;cnt.late++;}}catch(x){}"
                // v1.4.37-beta44 (FIX B) — THE LOAD-PATH PARITY RECOMPUTE
                // (the brief's own law: every raster media re-checks its
                // ancestor counter parity at pin time AND on img load AND
                // in the late observer AND after lazy-load — the SPA
                // re-render timing can flip an ancestor counter AFTER the
                // walk spoke, and the old reEval only re-ran the rides).
                // The effective parity = ancInv (every counter flavor,
                // classes AND inline styles) + the own-filter state: an
                // ODD total under a real counter pins __boltMC (the
                // restore makes it even — face value); an EVEN total with
                // a stale MC lifts it. mcload counts the late landings
                // for the field read-back.
                + "try{var pv=ancInv(el);"
                + "if(pv===1&&inCounter(el)&&!el.classList.contains(MC)){"
                + "el.classList.add(MC);cnt.mc++;cnt.mcload++;}"
                + "else if(pv!==1&&el.classList.contains(MC)){"
                + "el.classList.remove(MC);}}catch(x){}"
                + "}catch(x){}}"
                + "function rePass(){try{"
                // v1.4.37-beta49 — THE RE-PASS BUDGET RESET: the walk's
                // cnt.pix closure never reset before — a walk that
                // exhausted PIX_MAX left the 1s/3s re-passes sampling
                // NOTHING (pixMono returned null at the dead budget and
                // every deferred raster-data unknown stayed preserved
                // forever — the stranding corpse the brief named). Each
                // sweep re-arms the sampler (bounded by PIX_MAX itself,
                // and the pixCache never re-samples an answered src).
                + "cnt.pix=0;"
                + "for(var q=0;q<defer.length;q++){reEval(defer[q]);}"
                + "}catch(x){}}"
                + "function armDeferred(){try{"
                + "if(!defer.length)return;"
                + "setTimeout(rePass,1000);"
                + "setTimeout(rePass,3000);"
                + "var rz=function(){rePass();};"
                + "window.addEventListener('resize',rz);"
                + "window.addEventListener('orientationchange',rz);"
                + "setTimeout(function(){try{window.removeEventListener('resize',rz);"
                + "window.removeEventListener('orientationchange',rz);}catch(x){}},30000);"
                + "}catch(x){}}"
                + "function chunk(){try{var t0=Date.now();"
                // v1.4.37-beta30 (P1) — the dead-hand law chunk half: a
                // toggle-off mid-walk (16 ms slices with 40 ms breathers)
                // must stop pinning too — the flag is the walk-s only
                // authority once the clear runs.
                + "if(!window.__boltDKrun)return;"
                + "for(;i<all.length&&n<3500;i++){pinEl(all[i]);"
                + "if((i&63)===0&&Date.now()-t0>16)break;}}catch(x){}"
                + "if(i<all.length&&n<3500)setTimeout(chunk,40);"
                + "else{try{if(document.body)parityEl(document.body,1,null);}catch(x){}"
                // v1.4.23 — the bounded rescue, then the census publish
                + "try{rescuePass();}catch(x){}"
                // v1.4.37-beta20 (P4) — the input island rides right after
                + "try{inputPass();}catch(x){}"
                // v1.4.26 — the deferred queue's delayed + resize sweeps
                + "try{armDeferred();}catch(x){}"
                + "try{window.__boltDarkCount=cnt;}catch(x){}"
                + "try{"
                // the late-nodes observer (12 s, then rest) — added subtrees
                // go through BOTH passes.
                // v1.4.37-beta64 — THE STREAMING THROTTLE (the ChatGPT
                // leg; the brain's brief: 'for a FORCED-dark site whose
                // DOM mutates faster than N mutations/sec, COALESCE the
                // dark re-decide... to at most one pass per ~500 ms (a
                // trailing-edge debounce), never per-mutation': the old
                // shape walked EVERY added subtree through both() inside
                // the observer callback itself — on a token-streaming SPA
                // (chatgpt: many mutation bursts per second, each carrying
                // a whole subtree) that is a per-TOKEN walk with a
                // getComputedStyle per element. THE LAW NOW: the observer
                // BUFFERS added nodes into a capped pending set (400
                // elements — the overflow drops honestly: the first 400
                // of a burst carry the page) and ONE trailing pass runs
                // ~500 ms after the last batch (moc counts the mutation
                // batches seen, mop the passes actually run — the
                // mo-coalesce diag's own ratio). THE TRAILING PASS ALWAYS
                // LANDS (the frozen law): a settled DOM's last buffer
                // gets its walk — the timer re-arms on every batch and
                // fires 500 ms after the last one, and the 12 s window's
                // own close (the flush below) walks whatever is still
                // pending.
                // v1.4.37-beta30 (P1) — THE DEAD-HAND LAW (kept verbatim):
                // the late observer must never write a pin after the
                // inversion is PULLED (darkClearJs disconnects it through
                // the window.__boltDKmo handle); the flag gates the
                // trailing pass too, and a cleared page drops its buffer.
                + "var pend=[];"
                + "var mo=new MutationObserver(function(muts){"
                + "if(!window.__boltDKrun)return;"
                + "try{cnt.moc++;}catch(x){}"
                + "for(var m=0;m<muts.length;m++){var ad=muts[m].addedNodes;"
                + "for(var k=0;k<ad.length;k++){var nd=ad[k];"
                + "if(!nd||nd.nodeType!==1)continue;"
                + "if(pend.length<400)pend.push(nd);}}"
                + "if(window.__boltDKtm)return;"
                + "window.__boltDKtm=setTimeout(function(){"
                + "try{window.__boltDKtm=0;"
                + "if(!window.__boltDKrun){pend.length=0;return;}"
                + "try{cnt.mop++;}catch(x){}"
                + "var q=pend;pend=[];"
                + "for(var k2=0;k2<q.length;k2++){var nd2=q[k2];"
                + "try{if(nd2.querySelectorAll){var sub=nd2.querySelectorAll('*');"
                + "for(var s2=0;s2<sub.length&&n<4500;s2++)both(sub[s2]);}both(nd2);}catch(x){}}"
                // v1.4.37-beta55 — the late batch feeds the TC builder at once
                // (a late favicon clone lands with its walk, not 400 ms later).
                + "try{tcBuild();}catch(x){}"
                + "}catch(x){}"
                + "},500);});"
                + "mo.observe(document.body,{childList:true,subtree:true});"
                + "window.__boltDKmo=mo;"
                + "setTimeout(function(){try{mo.disconnect();"
                + "if(window.__boltDKtm){clearTimeout(window.__boltDKtm);window.__boltDKtm=0;}"
                // v1.4.37-beta64 — THE 12 s FLUSH (the trailing-pass-lands
                // law's own belt): the window's close walks the buffer the
                // 500 ms timer never got to (the stream ended inside the
                // last window) — the settled DOM always gets its last pass.
                + "try{if(pend.length&&window.__boltDKrun){"
                + "var q2=pend;pend=[];"
                + "for(var k3=0;k3<q2.length;k3++){var nd3=q2[k3];"
                + "try{if(nd3.querySelectorAll){var sub3=nd3.querySelectorAll('*');"
                + "for(var s3=0;s3<sub3.length&&n<4500;s3++)both(sub3[s3]);}both(nd3);}catch(x){}}"
                + "try{cnt.mop++;}catch(x){}"
                + "try{tcBuild();}catch(x){}}}catch(x){}"
                + "}catch(x){}},12000);"
                + "}catch(x){}}"
                + "}chunk();}catch(e){}})()";
    }

    /** v1.4.23 — THE CENSUS READER: darkSmartJs publishes its per-page
     *  decision counts into window.__boltDarkCount ({small, ic, ni,
     *  rescue, mono, fi, late, keep}); this reader returns them as the display
     *  string the BrowserActivity diag line logs after the 2.5 s late
     *  re-probe (dark icons <host> small=N ic=N ni=N rescue=N mono=N fi=N
     *  late=N keep=N). Empty string when the walk has not published yet (no
     *  inversion ran / not yet). v1.4.24: mono counts the small media
     *  classed monochrome glyphs — the over-keep corpse read-back field.
     *  v1.4.25: fi counts the font-icon glyph elements the walk saw (and
     *  lifted to the visible light where pinned dark/mid on a preserved
     *  dark ground). v1.4.26: late counts the deferred icons that became IC
     *  after their decode/layout (the hamburger race read-back — the field
     *  line should read late>=1 on the the portal-fixture site); keep counts the
     *  contrast-aware PRESERVES (the designed chips kept as designed — the
     *  five colored buttons + badges of the black-on-black corpse). */
    public static String darkCountJs() {
        return "(function(){try{var o=window.__boltDarkCount;"
                + "if(!o)return '';"
                + "return 'small='+o.small+' ic='+o.ic+' ni='+o.ni"
                + "+' rescue='+o.rescue+' mono='+(o.mono||0)+' fi='+(o.fi||0)"
                + "+' late='+(o.late||0)+' keep='+(o.keep||0)"
                + "+' il='+(o.ilight||0)+' id='+(o.idark||0)+' pix='+(o.pix||0)+' svt='+(o.svt||0)+' cvx='+(o.cvx||0)+' clip='+(o.clip||0)+' lg='+(o.lg||0)"
                // v1.4.37-beta44 (FIX B) — the MC decisions ride the
                // read-back (mc = the walk's parity pins, mcl = the
                // load-path recomputes) so the next field log names the
                // counter restore's own numbers beside the audit's live
                // DOM count
                // v1.4.37-beta47 (FIX 1) — the flags-preserve census rides
                // the readback (flg= the marker preserves, unk= the
                // unknown preserves) so the next field log decomposes the
                // small-img preserve decisions the cricinfo round armed.
                + "+' mc='+(o.mc||0)+' mcl='+(o.mcload||0)"
                + "+' flg='+(o.flg||0)+' unk='+(o.unk||0)+' dur='+(o.dur||0)"
                // v1.4.37-beta50 — THE MONO DECOMPOSITION TAILS (the
                //  autopsy's census half: mg= the inline-svg paint-law mono
                //  verdicts, md= the svg-data paint-read mono, mp= the
                //  pixel-truth mono, mi= the named-wrapper rides) so the
                //  next log decomposes the mono bucket by the door it took.
                // v1.4.37-beta52 — vr replaces cr (the vivid-ride count —
                //  rides whose SVG carries a vivid child paint, the
                //  favicon corpse signature; the next log must read vr=0;
                //  the cr census retired with the crisp rollback).
                // v1.4.37-beta55 — THE TRUE-COLOR CENSUS rides the readback:
                // tcb = clones built (the lossless renders), tcr = retired
                // (removed/hidden/src-swap), tca = animated-retired (an
                // original that moved with no scroll between polls — back to
                // the counter), tcf = failed (no popover support / exception —
                // the old-WebView class), tccap = over the 24/48 cap, tcs =
                // syncs. The acceptance: on google tcb>=1 tcf=0 and the
                // tcpix line (BrowserActivity.logDarkTcpix) reads the declared hex.
                // v1.4.37-beta61 — THE DOC-ANCHOR TAIL: tcm (1=doc-anchor —
                // the acceptance line reads tcm=1), tcev (IO evictions at
                // the cap — the Play Store scroll-down/back-up reads
                // tcev>0 tccap~0 tca=0), tcl (layout re-syncs where the doc
                // rect moved), tci (inner-scroller records — the gauge);
                // tcs counts the inner/layout syncs now (the drop IS the
                // scroll-free proof: a document scroll fires none).
                + "+' mg='+(o.mg||0)+' md='+(o.md||0)+' mp='+(o.mp||0)+' mi='+(o.mi||0)+' vr='+(o.vr||0)"
                + "+' tcb='+(o.tcb||0)+' tcr='+(o.tcr||0)+' tca='+(o.tca||0)"
                + "+' tcf='+(o.tcf||0)+' tccap='+(o.tccap||0)+' tcs='+(o.tcs||0)"
                + "+' tcm='+(o.tcm||0)+' tcev='+(o.tcev||0)+' tcl='+(o.tcl||0)+' tci='+(o.tci||0)"
                // v1.4.37-beta64 — THE STREAMING THROTTLE TAIL (the
                // mo-coalesce census): moc = the mutation batches the
                // late-nodes observer SAW, mop = the trailing passes that
                // actually RAN (the coalescing ratio the diag line reads —
                // a token-streaming SPA pays ~1 pass per 500 ms window,
                // never per batch).
                + "+' moc='+(o.moc||0)+' mop='+(o.mop||0)"
                + "}catch(e){return ''}})()";
    }

    /** v1.4.37-beta50 — THE MONO AUTOPSY READER: darkSmartJs records the
     *  first 8 mono rides (window.__boltAU) and the first 8 NEW-door
     *  preserves (window.__boltAP — the gray-veto gv, the svg-data
     *  paint-read pr and the beta52 child-paint veto cp) as compact
     *  tag|scheme|branch|hex entries; this reader returns them beside
     *  the census line so the next field log names the exact door the
     *  YouTube favicon took (tag, src-scheme, the monoOf branch, the
     *  paint hex — the brain's own autopsy ask, the diag-as-truth law).
     *  v1.4.37-beta52 — THE VIVIDRIDE SEGMENT (the blind-autopsy fix):
     *  the first 8 VIVID rides ride window.__boltVR (a ride whose SVG
     *  carries a vivid child paint — the corpse signature the first-8
     *  ride cap hid under 825 gray glyphs; the ride entry itself now
     *  records the ACTUAL vivid hex, never the inherited gray) and this
     *  reader appends them as vividride= so the favicon's door surfaces
     *  in the next log whatever the gray-ride volume; vr=0 in the census
     *  plus an EMPTY vividride segment is the round's own acceptance.
     *  Privacy-safe: scheme CLASSES and hex colors, never raw URLs.
     *  Empty string when nothing recorded. */
    /** v1.4.37-beta55 — THE COMPOSITED-PIXEL SAMPLE GEOMETRY (the brain's
     *  instrument clause: 'a device diag reading the composited color of a
     *  preserved colorful element vs its declared hex — the loss proof and
     *  the fix proof'). Returns up to 3 TRUE-COLOR clones whose ORIGINAL is
     *  fully inside the viewport as 'innerWidth x,y,w,h,declaredHex;...' in
     *  CSS px (the clone sits exactly over the original's viewport rect; the
     *  declared hex is the markP vivid hex stashed on the element). The
     *  BrowserActivity half draws the WebView into a bitmap and reads a 5x5
     *  grid inside each rect — the composited colour the user actually sees.
     *  Empty string when no clone is in the viewport (the line then reads
     *  tcpix=none — honest, never a guess). Privacy-safe: numbers + hex. */
    public static String darkTcSampleJs() {
        return "(function(){try{"
                + "var L=window.__boltTCs||[];var o=[];"
                + "for(var i=0;i<L.length&&o.length<3;i++){var el=L[i].el;"
                + "var r=el.getBoundingClientRect();"
                + "if(r.width<8||r.height<8||r.left<0||r.top<0||r.right>window.innerWidth||r.bottom>window.innerHeight)continue;"
                + "var hx=el.__boltTChx||'-';"
                + "o.push(window.innerWidth+','+Math.round(r.left)+','+Math.round(r.top)+','+Math.round(r.width)+','+Math.round(r.height)+','+hx);}"
                + "return o.join(';');}catch(e){return ''}})()";
    }

    public static String darkAutopsyJs() {
        return "(function(){try{"
                + "var R=window.__boltAU||[],P=window.__boltAP||[],V=window.__boltVR||[];"
                + "var f=function(a){var o=[];"
                + "for(var i=0;i<a.length&&i<8;i++)o.push(a[i]);"
                + "return o.join(' ');};"
                + "var r=f(R),p=f(P),v=f(V);"
                + "return (r||p||v)?('ride='+(r||'-')+' preserved='+(p||'-')"
                + "+((v)?(' vividride='+v):'')):'';"
                + "}catch(e){return ''}})()";
    }

    // v1.4.37-beta52 (FIX 3) — THE CRISP ROLLBACK: the beta51
    //  darkSvgCrispJs reader RETIRES with the whole __boltCR arm (the
    //  owner dropped the blur ask; the composited-layer memory cost
    //  bought no crisp gain). No evaluateJavascript rides this method
    //  after the rollback; check_dark_js drops it from the standing
    //  syntax-gate list the same round.


    /** v1.4.37-beta31 (P8) — THE DARK AUDIT LINE (the vaguer-description
     *  law: the field reports "dark mode looks wrong on site X" and the
     *  next session needs the exact applied state, not guesses). One read
     *  answers the three layers: the SHEET (bolt-darkcss present? the
     *  fix sheet bolt-darkfix?), the WALK (the __boltDKrun flag + the
     *  live class census on the DOM), and the doc-start seed marker. A
     *  "still black with dark off" report now names which layer survived
     *  (sheet=1 under an OFF state is the residue; sheet=0 walk=1 names
     *  the class-only leftover shape). (single-quoted JS only — the
     *  extractor law) */
    public static String darkAuditJs() {
        // v1.4.37-beta45 (FIX 2) — the audit grows the RENDERER segment
        // (r=/stub=): the same stub-aware readback the theme-commit line
        // carries — the ORIGINAL matchMedia the stub saved
        // (window.__boltMM) when armed, the live matchMedia otherwise —
        // so the ONE audit line after a native-dark strip reads
        // sheet=0 walk=0 r=1 stub=0, the round's whole acceptance proof
        // (the renderer held its night scheme AND Bolt's paint is gone).
        return "(function(){try{"
                + "var q=function(c){try{return document.querySelectorAll('.'+c).length;}catch(e){return 0}};"
                + "var stub=(typeof window.__boltMM==='function')?1:0;"
                + "var mm=stub?window.__boltMM:window.matchMedia;"
                + "var r='?';try{r=(typeof mm==='function')"
                + "&&mm.call(window,'(prefers-color-scheme: dark)').matches?'1':'0';"
                + "}catch(e){r='?'}"
                + "return 'sheet='+(document.getElementById('bolt-darkcss')?1:0)"
                + "+' fix='+(document.getElementById('bolt-darkfix')?1:0)"
                + "+' walk='+(window.__boltDKrun?1:0)"
                + "+' seed='+(window.__boltDkPre?1:0)"
                + "+' dk='+q('__boltDK')+' ni='+q('__boltNI')+' ic='+q('__boltIC')"
                + "+' mc='+q('__boltMC')+' sv='+q('__boltSV')"
                + "+' r='+r+' stub='+stub;"
                + "}catch(e){return 'err'}})()";
    }

    /**
     * v1.4.37-beta34 (P4) — THE LIGHT-MODE RESIDUE AUDIT (the field: "the
     * dark text on dark background issue is still here in lightmode. It is
     * probably some rendering or visual issue as the htmls don't carry the
     * same issue" — the saved HTML is clean, so the residue class is a
     * PAINT-state corpse). THE PROBE: sweep the first ~500 rendered
     * elements of the finished LIGHT page and count the ones whose own
     * text color AND effective background are BOTH dark (luma < 0.35
     * each) — the unreadable shape the field actually sees. Bounded by
     * count and by ~20 ms of wall clock; the answer names the count and
     * the first offender's tag+class so the next field report carries
     * WHERE the residue paints. '0' = nothing dark-on-dark (the site's
     * own CSS, nothing Bolt-side).
     * v1.4.37-beta36 (P2) — THE CAUSE TWIN: the answer now carries the
     * offender's computed COLOR and the dark BACKGROUND hex too, and the
     * residue CAUSE discriminator — whether Bolt's own dark machinery is
     * LIVE in this document (the bolt-darkcss sheet / the __boltDK|NI|IC
     * pins) — so the caller can tag cause=forcedark (Bolt's inversion
     * left it) vs cause=site (the site's own CSS paints it). Shape:
     * n:tag.cls:fgHex:bgHex:sheet (sheet=1 while any dark pin lives).
     */
    public static String lightAuditJs() { return lightAuditJs(false); }

    /** v1.4.37-beta37 (P2) — THE LATE/FULL-DOCUMENT TWIN (the brief's ask,
     * verified against the beta36 live probe): the finish-time probe is
     * TEMPORALLY BLIND (the residue class paints AFTER the finish — the
     * beta31 evidence method's own law: a renderer state that leaves no
     * DOM evidence at commit time) and CAPS at the first 500 DOM elements
     * in document order (deep page sections after a 500-element header
     * stack were never audited — thedailystar's article body lives past
     * the cap). [full]=true walks the WHOLE document (bounded 4000
     * elements / 60 ms — the cost of honesty on a Helio G70) and appends
     * the RENDERER'S OWN prefers-color-scheme answer to the same line —
     * the residue moment is the ONLY moment that readback matters (a
     * light site answering renderer=1 at the residue names the
     * night-config leak class in one line). The answer shape grows a
     * sixth segment: n:tag.cls:fgHex:bgHex:sheet:scheme ('?' when
     * matchMedia is absent). The coverage rides the tail:
     * …:scheme:covered/total so a capped walk names itself. */
    public static String lightAuditJs(boolean full) {
        int cap = full ? 4000 : 500;
        long budget = full ? 60L : 20L;
        return "(function(){try{"
                + "function lum(r,g,b){return (0.2126*r+0.7152*g+0.0722*b)/255;}"
                + "function hex(s){try{var m=s&&s.match(/rgba?\\(([^)]+)\\)/);"
                + "if(!m)return '';var p=m[1].split(',');"
                + "return '#'+p.slice(0,3).map(function(v){var n=parseInt(v).toString(16);"
                + "return n.length<2?'0'+n:n;}).join('');}catch(e){return '';}}"
                + "function darkCol(s){try{var m=s&&s.match(/rgba?\\(([^)]+)\\)/);"
                + "if(!m)return null;var p=m[1].split(',');"
                + "var a=p.length>3?parseFloat(p[3]):1;if(a<0.4)return null;"
                + "return lum(+p[0],+p[1],+p[2])<0.35;}catch(e){return null;}}"
                + "var es=document.body?document.body.querySelectorAll('*'):[];"
                + "var n=0,first='',fg='',bgc='',t0=Date.now();"
                + "var cov=0;"
                + "for(var i=0;i<es.length&&i<" + cap + "&&Date.now()-t0<" + budget + ";i++){"
                + "cov++;"
                + "try{var e=es[i];if(!e.textContent||!e.textContent.trim())continue;"
                + "var r=e.getBoundingClientRect();if(r.width<2||r.height<2)continue;"
                + "var cs=getComputedStyle(e);"
                + "var td=darkCol(cs.color);if(td!==true)continue;"
                + "var bg=null,el=e;var hops=0;"
                + "while(el&&el!==document.documentElement&&hops<8){"
                + "var c2=getComputedStyle(el).backgroundColor;var d2=darkCol(c2);"
                + "if(d2===true){bg=true;if(!bgc)bgc=hex(c2);break;}"
                + "if(c2&&c2.indexOf('(0, 0, 0, 0)')<0"
                + "&&c2.indexOf('rgba(0, 0, 0, 0)')<0&&c2!=='transparent'){break;}"
                + "el=el.parentElement;hops++;}"
                + "if(bg){n++;if(!first){first=e.tagName.toLowerCase()"
                + "+(e.className&&typeof e.className==='string'"
                + "?'.'+e.className.trim().split(/\\s+/).slice(0,2).join('.'):'');"
                + "fg=hex(cs.color);}}"
                + "}catch(x){}}"
                + "var q=function(c){try{return document.querySelectorAll('.'+c).length;}catch(e){return 0}};"
                + "var sheet=((document.getElementById('bolt-darkcss')?1:0)"
                + "+q('__boltDK')+q('__boltNI')+q('__boltIC')+q('__boltMC')+q('__boltSV'))>0?1:0;"
                // v1.4.37-beta38 (P1) — THE STUB-POISONED READBACK (the
                // brain's renderer= ask, root-caused against the live
                // code this round): the old readback called
                // window.matchMedia — WHICH IS THE STUB whenever
                // darkSchemeJs armed (the stub answers matches:true for
                // every prefers-color-scheme query), so renderer=1 could
                // be the STUB'S OWN FINGERPRINT, not the renderer's
                // truth. The readback now prefers the ORIGINAL function
                // the stub saved under window.__boltMM (darkClearJs
                // restores it; its presence names the armed state) and
                // the answer carries stub=1|0: renderer=0 stub=1 = the
                // CSS renderer is LIGHT and the page's JS theme read dark
                // because BOLT told it to — the torn-page class, named in
                // one segment instead of masquerading as a night config.
                + "var stub=(typeof window.__boltMM==='function')?1:0;"
                + "var mm=stub?window.__boltMM:window.matchMedia;"
                + "var sch='?';try{sch=(typeof mm==='function')"
                + "&&mm.call(window,'(prefers-color-scheme: dark)').matches?'1':'0';"
                + "}catch(e){sch='?'}"
                + "var tot=es.length;"
                + "return n>0?n+':'+first.slice(0,40)+':'+fg+':'+bgc+':'+sheet+':'+sch+':'+stub+':'+cov+'/'+tot"
                + ":'0::::'+sheet+':'+sch+':'+stub+':'+cov+'/'+tot;"
                + "}catch(e){return '0'}})()";
    }

    /** v1.3.92 — THE FULL CLEAR: pulling the inversion (already-dark page,
     *  late re-probe flip) must also STRIP the pin/walk classes — .__boltNI
     *  and .__boltDK each carry an ACTIVE filter of their own, so leaving
     *  them on a de-inverted page paints INVERTED PATCHES over the site's
     *  own colors. Also clears the run flag so a re-inject of darkSmartJs
     *  (same document, SPA) starts clean. */
    public static String darkClearJs() {
        return "(function(){try{"
                + "var s=document.getElementById('bolt-darkcss');if(s)s.remove();"
                + "var sdr=document.getElementById('bolt-darkreader');if(sdr)sdr.remove();"
                // v1.4.37-beta31 (P2) — the manual dark-fix sheet rides out
                // with the dark sheet (a leftover fix filter would paint
                // inverted patches on the now-light page).
                + "var fx=document.getElementById('bolt-darkfix');if(fx)fx.remove();"
                // v1.4.20 — the pseudo-floor sheet rides out with the rest
                + "var ps=document.getElementById('bolt-psfl');if(ps)ps.remove();"
                // v1.4.37-beta30 (P1) — THE DEAD-HAND KILL: the late-
                // nodes observer (window.__boltDKmo, set by the walk)
                // is DISCONNECTED here — a live observer kept writing
                // fresh inverted pins on every lazily-added node for up
                // to 12 s AFTER the clear, painting dark borders and
                // dark text over the now-light page (the thedailystar
                // partially-black-with-dark-off corpse).
                + "try{if(window.__boltDKmo){window.__boltDKmo.disconnect();"
                + "window.__boltDKmo=null;}}catch(e){}"
                // v1.4.37-beta26 (P2) — .__boltMC rides out with the rest
                // (the counter-restore class carries an ACTIVE filter; a
                // leftover paints an inverted photo on the pulled page)
                + "var cl=document.querySelectorAll('.__boltNI,.__boltDK,.__boltIC,.__boltIF,.__boltMC,.__boltL,.__boltD,.__boltTCH');"
                + "for(var i=0;i<cl.length;i++){cl[i].classList.remove('__boltNI');"
                + "cl[i].classList.remove('__boltDK');"
                + "cl[i].classList.remove('__boltIC');"
                + "cl[i].classList.remove('__boltIF');"
                + "cl[i].classList.remove('__boltMC');"
                + "cl[i].classList.remove('__boltL');"
                + "cl[i].classList.remove('__boltD');cl[i].classList.remove('__boltTCH');}"
                // v1.4.19 — THE STROKE-FLOOR RESTORE: the walk's inline
                // color/border-color writes are sticky, so pulling the
                // inversion must put the ORIGINAL inline values back (the
                // exact pre-write strings are stored in data-boltsv; null
                // means the property was never inline — remove it).
                // v1.4.20 — the store grew with the icon floor (stroke,
                // fill, stroke-width), the thickness bump (border-width)
                // and the icon-font text stroke — every field restores the
                // same exact-or-remove way.
                + "var sv=document.querySelectorAll('.__boltSV');"
                + "for(var k=0;k<sv.length;k++){var el=sv[k];var o=null;"
                + "try{o=JSON.parse(el.getAttribute('data-boltsv')||'{}');}catch(e){}"
                + "try{if(o&&o.c)el.style.color=o.c;else el.style.removeProperty('color');}catch(e){}"
                + "try{if(o&&o.b)el.style.borderColor=o.b;else el.style.removeProperty('border-color');}catch(e){}"
                + "try{if(o&&o.s)el.style.stroke=o.s;else el.style.removeProperty('stroke');}catch(e){}"
                + "try{if(o&&o.f)el.style.fill=o.f;else el.style.removeProperty('fill');}catch(e){}"
                + "try{if(o&&o.w)el.style.strokeWidth=o.w;else el.style.removeProperty('stroke-width');}catch(e){}"
                + "try{if(o&&o.W)el.style.borderWidth=o.W;else el.style.removeProperty('border-width');}catch(e){}"
                + "try{if(o&&o.t)el.style.webkitTextStroke=o.t;else el.style.removeProperty('-webkit-text-stroke');}catch(e){}"
                + "try{el.removeAttribute('data-boltsv');}catch(e){}"
                + "try{el.removeAttribute('data-boltpb');}catch(e){}"
                + "try{el.removeAttribute('data-boltpa');}catch(e){}"
                + "el.classList.remove('__boltSV');}"
                                // v1.4.23 — the census object rides out with the run flag
                + "try{if(window.__boltTCKill){window.__boltTCKill();window.__boltTCKill=null;}}catch(e){}"
                + "var tch=document.querySelectorAll('.__boltTCH');"
                + "for(var ti=0;ti<tch.length;ti++){tch[ti].classList.remove('__boltTCH');}"
                + "try{delete window.__boltDKrun;}catch(e){}"
                + "try{delete window.__boltDarkCount;}catch(e){}"
                // v1.4.37-beta47 (FIX 3) — the seed marker rides out with the
                // run flag (a pulled inversion must never read seed=1)
                + "try{delete window.__boltDkPre;}catch(e){}"
                // v1.4.37-beta33 (P3) — THE SCHEME-STUB RESTORE (the
                // light-mode residue's third home): darkSchemeJs stubbed
                // window.matchMedia to answer dark; the stub outlived every
                // OFF toggle (a live document keeps answering dark forever,
                // and a site with a JS-driven theme re-reading it after the
                // toggle darkens itself under a light page state). The
                // clear now swaps the REAL matchMedia back and drops both
                // markers — the OFF-state page reads its own theme again.
                + "try{if(window.__boltMM){window.matchMedia=window.__boltMM;"
                + "try{delete window.__boltMM;}catch(e){}}}catch(e){}"
                + "try{delete window.__boltScheme;}catch(e){}"
                + "}catch(e){}})();";
    }

    /** v1.4.37-beta43 (P3) — THE COSMETIC STRIP (the resolved-dark site's
     *  half of the clear): everything darkClearJs strips — the sheets
     *  (darkcss/darkfix/psfl), the dead-hand observer, every __bolt*
     *  class, the sticky inline restores, the run flag — WITHOUT the
     *  matchMedia restore and WITHOUT the __boltScheme deletion: the
     *  page's JS-side scheme answer stays whatever it currently is (the
     *  renderer's own scheme since beta43's P1; the armed stub as the
     *  fallback where the theme-flag leg did not land). THE LAW (the
     *  brief's): the FULL clear — which restores the raw matchMedia —
     *  runs ONLY when the site resolves LIGHT (the off-clear, the
     *  toggles' OFF leg); a resolved-dark native site pulls Bolt's own
     *  paint, never the page's scheme. THE CORPSE the split kills: the
     *  native-site/late-flip branches ran the full clear on
     *  github/cricinfo, restored a LIGHT matchMedia under a LIGHT
     *  renderer, and the site reverted to light seconds after going
     *  dark. (Identical idempotence: a clean page strips to a no-op.) */
    public static String darkStripJs() {
        return "(function(){try{"
                + "var s=document.getElementById('bolt-darkcss');if(s)s.remove();"
                + "var sdr=document.getElementById('bolt-darkreader');if(sdr)sdr.remove();"
                + "var fx=document.getElementById('bolt-darkfix');if(fx)fx.remove();"
                + "var ps=document.getElementById('bolt-psfl');if(ps)ps.remove();"
                + "try{if(window.__boltDKmo){window.__boltDKmo.disconnect();"
                + "window.__boltDKmo=null;}}catch(e){}"
                + "var cl=document.querySelectorAll('.__boltNI,.__boltDK,.__boltIC,.__boltIF,.__boltMC,.__boltL,.__boltD,.__boltTCH');"
                + "for(var i=0;i<cl.length;i++){cl[i].classList.remove('__boltNI');"
                + "cl[i].classList.remove('__boltDK');"
                + "cl[i].classList.remove('__boltIC');"
                + "cl[i].classList.remove('__boltIF');"
                + "cl[i].classList.remove('__boltMC');"
                + "cl[i].classList.remove('__boltL');"
                + "cl[i].classList.remove('__boltD');cl[i].classList.remove('__boltTCH');}"
                + "var sv=document.querySelectorAll('.__boltSV');"
                + "for(var k=0;k<sv.length;k++){var el=sv[k];var o=null;"
                + "try{o=JSON.parse(el.getAttribute('data-boltsv')||'{}');}catch(e){}"
                + "try{if(o&&o.c)el.style.color=o.c;else el.style.removeProperty('color');}catch(e){}"
                + "try{if(o&&o.b)el.style.borderColor=o.b;else el.style.removeProperty('border-color');}catch(e){}"
                + "try{if(o&&o.s)el.style.stroke=o.s;else el.style.removeProperty('stroke');}catch(e){}"
                + "try{if(o&&o.f)el.style.fill=o.f;else el.style.removeProperty('fill');}catch(e){}"
                + "try{if(o&&o.w)el.style.strokeWidth=o.w;else el.style.removeProperty('stroke-width');}catch(e){}"
                + "try{if(o&&o.W)el.style.borderWidth=o.W;else el.style.removeProperty('border-width');}catch(e){}"
                + "try{if(o&&o.t)el.style.webkitTextStroke=o.t;else el.style.removeProperty('-webkit-text-stroke');}catch(e){}"
                + "try{el.removeAttribute('data-boltsv');}catch(e){}"
                + "try{el.removeAttribute('data-boltpb');}catch(e){}"
                + "try{el.removeAttribute('data-boltpa');}catch(e){}"
                + "el.classList.remove('__boltSV');}"
                + "try{if(window.__boltTCKill){window.__boltTCKill();window.__boltTCKill=null;}}catch(e){}"
                + "var tch=document.querySelectorAll('.__boltTCH');"
                + "for(var ti=0;ti<tch.length;ti++){tch[ti].classList.remove('__boltTCH');}"
                + "try{delete window.__boltDKrun;}catch(e){}"
                + "try{delete window.__boltDarkCount;}catch(e){}"
                // v1.4.37-beta47 (FIX 3) — the seed marker rides out with the
                // run flag (a pulled inversion must never read seed=1)
                + "try{delete window.__boltDkPre;}catch(e){}"
                + "}catch(e){}})();";
    }

    /** v1.4.37-beta48 (FIX 2) — THE FULLSCREEN DOOR's strip half (the
     *  brain's brief: "strip the root sheet on fs enter, restore on fs
     *  hide"). The custom-view fullscreen path hands the video surface
     * to the app (onShowCustomView) and the root html filter rides it —
     * the standing media counter never reached the top layer (the
     * 12-18 field log: youtube fullscreen video INVERTED). THE LAW: on
     * fs enter the page strips EVERY Bolt paint — the sheets AND every
     * __bolt* class AND the sticky inline writes (the exact
     * darkStripJs, the native-site discipline: the page's own scheme
     * untouched) — so whatever surface composites the fullscreen video
     * carries no inversion at all; the return names whether a dark
     * sheet was actually present ('1'/'0') so the door only records a
     * restore for a page it actually stripped. The fs hide restore
     * ([darkFsRestoreJs]) re-lands the sheet pair. Idempotent on a
     * clean page (the strip's own law). */
    public static String darkFsStripJs() {
        return "(function(){try{var had=document.getElementById('bolt-darkcss')?1:0;"
                + "if(!had)had=document.getElementById('bolt-darkreader')?1:0;"
                + darkStripJs()
                + "try{window.__boltFsDk=had;}catch(e){}"
                + "return ''+had;}catch(e){return '0'}})()";
    }

    /** v1.4.37-beta48 (FIX 2) — THE FULLSCREEN DOOR's restore half: the
     *  fs exit re-lands the dark sheet pair (the engine sheet + the
     *  site's manual fixes) through the SAME idempotent cssInjectOnce
     *  the commit pass trusts — the walk (darkSmartJs, evaluated by the
     *  door right after this) re-classes the live DOM the way the
     *  commit pass would. The live-state guard lives at the DOOR (the
     *  user who pulled dark OFF inside the fullscreen never gets the
     *  sheet back). */
    public static String darkFsRestoreJs(String fixCss) {
        return "(function(){try{"
                + cssInjectOnce("bolt-darkcss", darkFallbackCss())
                + (fixCss == null || fixCss.isEmpty() ? "" :
                        cssInjectOnce("bolt-darkfix", fixCss))
                + "return '1';}catch(e){return '0'}})()";
    }

    /** Dark Reader variant of the fullscreen restore: lands the Dark
     *  Reader sheet (bolt-darkreader) instead of the classic one. */
    public static String darkFsRestoreDarkReaderJs(String fixCss) {
        return "(function(){try{"
                + cssInjectOnce("bolt-darkreader", darkReaderCss())
                + (fixCss == null || fixCss.isEmpty() ? "" :
                        cssInjectOnce("bolt-darkfix", fixCss))
                + "return '1';}catch(e){return '0'}})()";
    }

    /** v1.4.37-beta59 — THE THEME-WATCH JS (the brain's beta59 brief,
     *  MAINTAINER 33a7754; the owner's 12-21 15:11 beta58 log: chess.com
     *  starts BRIGHT — its verdict reads cache-light so the commit door
     *  immediate-forced, the site's own dark theme lands seconds later
     *  UNDER the sheet, and only the 2.5 s backstop healed it = a ~2 s
     *  bright window every first load). THE LAW: a MutationObserver on
     *  <html>'s attribute/class/color-scheme family re-runs THE VERDICT
     *  (darkIsNowJs, embedded by reference — the same verdict every door
     *  reads) after a 60 ms debounce (theme frameworks write in bursts);
     *  the FIRST dark read STRIPS instantly (the exact darkStripJs — the
     *  sheet, the walk classes, the sticky inline writes all lift) and
     *  raises window.__boltTW=1 — the Java half of the watch (the
     *  ~300/800/1500 ms re-probes + the 500 ms settle, BrowserActivity)
     *  reads the flag for the log and writes the verdicts into BOTH
     *  stores on its own confirming read. Self-disarming: the observer
     *  disconnects on the strip; a 6 s timeout retires a watch that
     *  never fired (a theme that never lands); a theme that lives on a
     *  wrapper div (no html-level signal — the beta58 honest gap) is
     *  caught by the Java re-probes reading the painted viewport.
     *  (single-quoted JS only — the extractor law; no double quotes in
     *  body comments) */
    public static String darkWatchJs() {
        return "(function(){try{"
                + "var V=function(){return " + darkIsNowJs() + ";};"
                + "var S=function(){" + darkStripJs() + "};"
                + "var tm=null;"
                + "var mo=new MutationObserver(function(){try{"
                + "if(tm)clearTimeout(tm);"
                + "tm=setTimeout(function(){try{"
                + "if(V()==='1'){S();try{window.__boltTW=1;}catch(x){}"
                + "try{mo.disconnect();}catch(x){}}"
                + "}catch(x){}},60);}catch(x){}});"
                + "try{mo.observe(document.documentElement,"
                + "{attributes:true,attributeFilter:['class','dark',"
                + "'color-scheme','data-theme','data-mode',"
                + "'data-color-mode','data-theme-mode',"
                + "'data-color-scheme']});}catch(x){}"
                + "setTimeout(function(){try{mo.disconnect();}catch(x){}}"
                + ",6000);"
                + "}catch(e){}})();";
    }

    /** v1.4.37-beta48 (FIX 1) — THE VIEWPORT-SAMPLE READ-BACK: the
     *  decision doors append vp=<d..l..x..> to their isDarkNow lines —
     *  the probe's own sample weights (window.__boltDkVp, set by
     *  darkIsNowJs at every run) so the field log reads the exact
     *  numbers behind every native-apply/force-apply/force-hold/
     *  late-flip verdict. */
    public static String darkVpReadJs() {
        return "(function(){try{return window.__boltDkVp||''}catch(e){return ''}})()";
    }

    /** v1.3.87 — remove an id'd style element (the already-dark gate must
     *  be able to clear an inversion a previous page state asked for —
     *  cssInjectOnce's contract with the adblock pass is no-op on empty). */
    public static String styleRemoveJs(String id) {
        return "(function(){try{var s=document.getElementById('" + id + "');if(s)s.remove();}catch(e){}})();";
    }

    /** page-data wipe executed on the live page before cookie expiry (site data clearing). */
    public static String wipePageData() {
        return "(function(){try{"
                + "try{localStorage.clear();}catch(e){}"
                + "try{sessionStorage.clear();}catch(e){}"
                + "try{var cs=document.cookie.split(';');for(var i=0;i<cs.length;i++){var k=cs[i].split('=')[0].trim();"
                + "document.cookie=k+'=;expires=Thu, 01 Jan 1970 00:00:00 GMT;path=/';"
                + "var ds=document.location.hostname.split('.');var dom='';"
                + "for(var j=ds.length-1;j>=0;j--){dom=(j===ds.length-1?ds[j]:ds[j]+'.'+dom);"
                + "document.cookie=k+'=;expires=Thu, 01 Jan 1970 00:00:00 GMT;path=/;domain='+dom;}}}catch(e){}"
                + "try{indexedDB.databases().then(function(dbs){dbs.forEach(function(db){indexedDB.deleteDatabase(db.name);});});}catch(e){}"
                + "try{caches.keys().then(function(ks){ks.forEach(function(k){caches.delete(k);});});}catch(e){}"
                + "try{navigator.serviceWorker.getRegistrations().then(function(rs){rs.forEach(function(r){r.unregister();});});}catch(e){}"
                + "try{window.stop();}catch(e){}"
                + "}catch(e){}})();";
    }
}
