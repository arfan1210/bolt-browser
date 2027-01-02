(function(){try{
if(window.__boltSj)return;window.__boltSj=1;
var R=[['trusted-edit-inbound-object','JSON.stringify','0','[?.attestationRequest][?.context.client.userAgent*="channel"].context.client[?.clientName=="WEB"]+={"clientScreen":"CHANNEL"}'],['trusted-edit-inbound-object','JSON.stringify','0','[?.attestationRequest][?.context.client.userAgent*="oaeb"]+={"params":"oAEBogYBLg"}'],['trusted-edit-inbound-object','JSON.stringify','0','[?.attestationRequest][?.context.client.userAgent*="eafg"]+={"params":"eAFgAQ"}'],['trusted-edit-inbound-object','JSON.stringify','0','[?.attestationRequest][?.context.client.userAgent=/channel|oaeb|eafg|yaf4/].playbackContext.contentPlaybackContext.referer=repl({"regex":"(?:#reloadxhr)?$"\\','"replacement":"#reloadxhr"})'],['trusted-edit-inbound-object','JSON.stringify','0','[?.createCommentParams].context.client.userAgent=repl({"regex":"/; (channel|oaeb|eafg|yaf4)\\b/"\\','"replacement":""})'],['trusted-edit-inbound-object','JSON.stringify','0','[?.serializedThirdPartyEmbedConfig][?.context.client.userAgent*="channel"].context.client[?.clientName=="WEB_EMBEDDED_PLAYER"]+={"clientScreen":"CHANNEL"}'],['trusted-edit-inbound-object','JSON.stringify','0','[?.serializedThirdPartyEmbedConfig][?.context.client.userAgent*="eafg"]+={"params":"eAFgAQ"}'],['trusted-edit-inbound-object','JSON.stringify','0','[?.context.thirdParty.embeddedPlayerContext][?.context.client.userAgent=/channel|eafg|yaf4/].playbackContext.contentPlaybackContext.referer=repl({"regex":"(?:#reloadxhr)?$"\\','"replacement":"#reloadxhr"})'],['nano-stb','[native code]','17000','0.001'],['json-prune-fetch-response','adPlacements adSlots playerResponse.adPlacements playerResponse.adSlots [].playerResponse.adPlacements [].playerResponse.adSlots','','propsToMatch','/\\/player(\\?|$)/'],['json-prune-fetch-response','adPlacements adSlots playerResponse.adPlacements playerResponse.adSlots','','propsToMatch','/playlist?'],['json-prune-xhr-response','adPlacements adSlots playerResponse.adPlacements playerResponse.adSlots [].playerResponse.adPlacements [].playerResponse.adSlots','','propsToMatch','/\\/player(?:\\?.+)?$/'],['trusted-replace-xhr-response','/"adPlacements.*?([A-Z]"\\}|"\\}{2\\','4})\\}\\]\\','/','','/playlist\\?list=|\\/player(?:\\?.+)?$|watch\\?[tv]=/'],['trusted-replace-xhr-response','/"adPlacements.*?("adSlots"|"adBreakHeartbeatParams")/gms','$1','/\\/player(?:\\?.+)?$/'],['trusted-rpfr','"adPlacements"','"no_ads"','player?'],['trusted-rpfr','"adSlots"','"no_ads"','player?'],['trusted-rpfr','"adSlots"','"no_ads"','/^\\W+$/'],['rmnt','script','window,"fetch"'],['trusted-prevent-dom-bypass','Node.prototype.appendChild','fetch'],['trusted-prevent-dom-bypass','Node.prototype.appendChild','Request'],['trusted-rpfr','"adSlots"','"no_ads"','/get_watch?'],['trusted-replace-xhr-response','/"adPlacements.*?([A-Z]"\\}|"\\}{2\\','4})\\}\\]\\','/','','/playlist\\?list=|\\/player(?:\\?.+)?$|watch\\?[tv]=/'],['trusted-replace-xhr-response','/"adPlacements.*?("adSlots"|"adBreakHeartbeatParams")/gms','$1','/\\/player(?:\\?.+)?$/'],['trusted-rpfr','"adPlacements"','"no_ads"','player?'],['trusted-rpfr','"adSlots"','"no_ads"','player?'],['set','ytInitialPlayerResponse.playerAds','undefined'],['set','ytInitialPlayerResponse.adPlacements','undefined'],['set','ytInitialPlayerResponse.adSlots','undefined'],['set','playerResponse.adPlacements','undefined'],['json-prune-fetch-response','reelWatchSequenceResponse.entries.[-].command.reelWatchEndpoint.adClientParams.isAd entries.[-].command.reelWatchEndpoint.adClientParams.isAd','','propsToMatch','url:/reel_watch_sequence?'],['json-prune','entries.[-].command.reelWatchEndpoint.adClientParams.isAd'],['no-xhr-if','/\\/api\\/stats\\/atr\\?.+?&rt=\\d+\\.\\d+.+?&volume=\\d+&cbr=.+?&fexp=v1%[-%0-9C]{300\\','}&.+?&muted=\\d(&vis=3)?&docid=/ method:POST'],['json-prune','contents.twoColumnBrowseResultsRenderer.tabs.[].tabRenderer.content.richGridRenderer.contents.[-].richItemRenderer.content.adSlotRenderer'],['json-prune','ytInitialData.contents.twoColumnBrowseResultsRenderer.tabs.[].tabRenderer.content.richGridRenderer.contents.[-].richItemRenderer.content.adSlotRenderer'],['set-constant','ytcfg.data_.EXPERIMENT_FLAGS.web_streaming_watch','false'],['json-prune','$.playerResponse[?(@.cards&&!@.playabilityStatus.miniplayer)].playerConfig.audioConfig.muteOnStart'],['json-prune','playerResponse.adPlacements playerResponse.playerAds playerResponse.adSlots adPlacements playerAds adSlots legacyImportant'],['json-prune','entries.[-].command.reelWatchEndpoint.adClientParams.isAd'],['set-constant','google_ad_status','1'],['set-constant','ytInitialPlayerResponse.adPlacements','undefined']];
function val(v){
 if(v==='true')return true;
 if(v==='false')return false;
 if(v==='undefined'||v==='')return undefined;
 if(v==='null')return null;
 if(v==='NaN')return NaN;
 if(v==='Infinity')return Infinity;
 if(v==='noopFunc')return function(){};
 if(v==='trueFunc')return function(){return true;};
 if(v==='falseFunc')return function(){return false;};
 if(v==='emptyArray'||v==='emptyArr')return [];
 if(v==='emptyObject'||v==='emptyObj')return {};
 if(v==='emptyString'||v==='emptyStr')return '';
 return v;
}
function walk(o,p){var a=p.split('.');for(var i=0;i<a.length-1;i++){if(o==null)return null;o=o[a[i]];}return[a,o,a[a.length-1]];}
function walkC(p){try{var a=String(p||'').split('.');if(a.length&&(a[0]==='window'||a[0]==='globalThis'))a.shift();var o=window;for(var i=0;i<a.length-1;i++){if(o[a[i]]==null||(typeof o[a[i]]!=='object'&&typeof o[a[i]]!=='function')){try{o[a[i]]={};}catch(e){return null;}}o=o[a[i]];}return[a,o,a[a.length-1]];}catch(e){return null;}}
// v1.4.37-beta72 (uBlock round 2) — THE LATE-ASSIGNMENT SET-CONSTANT: a
// page that replaces an object after document-start (upfilesgo.com's
// /_v/s.js sets window.vhit = {...}) used to wipe the constant. The first
// missing chain link now gets an accessor that patches the final property
// on every assignment (uBO's own set-constant trap shape).
function setConst(p,v){
 try{
  var a=String(p||'').split('.');
  if(a.length&&(a[0]==='window'||a[0]==='globalThis'))a.shift();
  if(!a.length)return;
  var last=a.pop();
  function def(o,key){try{Object.defineProperty(o,key,{get:function(){return v;},set:function(){},configurable:true,enumerable:true});}catch(e){try{o[key]=v;}catch(e2){}}}
  // v1.4.37-beta73 — patch the FINAL key on the object that owns it. The
  // old walk descended into the final property too, so a later
  // window.vhit={detectAdblock:fn} left fn in place (upfilesgo wall).
  function patch(o,rest){
   if(!rest||!rest.length){def(o,last);return o;}
   var fin=rest[rest.length-1];
   for(var k=0;k<rest.length-1;k++){var q=rest[k];if(o[q]==null||(typeof o[q]!=='object'&&typeof o[q]!=='function')){try{o[q]={};}catch(e){return o;}}o=o[q];}
   def(o,fin);return o;
  }
  var o=window;
  for(var i=0;i<a.length;i++){
   var cur=o[a[i]];
   if(cur==null||(typeof cur!=='object'&&typeof cur!=='function')){
    (function(parent,key,rest){
     var stored;
     function fix(x){if(!x||(typeof x!=='object'&&typeof x!=='function'))return x;return patch(x,rest);}
     try{
      Object.defineProperty(parent,key,{configurable:true,enumerable:true,
       get:function(){if(stored===undefined){stored=fix({});}return stored;},
       set:function(x){stored=fix(x);}
      });
     }catch(e){try{parent[key]=fix({});}catch(e2){}}
    })(o,a[i],a.slice(i+1));
    return;
   }
   o=cur;
  }
  def(o,last);
 }catch(e){}
}
// v1.4.37-beta72 (uBlock round 2) — timer pattern + delay (both must match
// when given; no args defuses every call, uBO/AdGuard semantics).
function tmL(p,d,f,ms){try{if(!p&&!d)return true;if(p&&!hit(p,String(f)))return false;if(d&&String(d)!==''&&Number(d)!==Number(ms))return false;return true;}catch(e){return false;}}
function rx(p){try{if(p&&p.length>1&&p.charAt(0)==='/'&&p.charAt(p.length-1)==='/')return new RegExp(p.slice(1,-1),'i');}catch(e){}return null;}
function hit(p,s){try{if(!p)return true;p=String(p);if(p.charAt(0)==='!'){return !hit(p.slice(1),s);}var r=rx(p);if(r)return r.test(String(s));return String(s).toLowerCase().indexOf(p.toLowerCase())>=0;}catch(e){return false;}}
var DOM=[];
for(var i=0;i<R.length;i++){
 var n=R[i][0],a1=R[i][1]||'',a2=R[i][2]||'',a3=R[i][3]||'';
 try{
  switch(n){
   case 'set-constant':case 'set':case 'trusted-set-constant':case 'trusted-set':{
    var scv=val(a2);
    if(a2==='noopFunc'&&/detectadblock$/i.test(String(a1||'')))scv=function(){return Promise.resolve(false);};
    setConst(a1,scv);
    break;}
   case 'aopr':case 'abort-on-property-read':case 'aost':case 'abort-on-stack-trace':case 'trusted-prevent-dom-bypass':{
    var w=walk(window,a1);if(!w)break;
    try{Object.defineProperty(w[1],w[2],{get:function(){throw new Error('[Bolt]');},set:function(){},configurable:true});}catch(e){}
    break;}
   case 'aopw':case 'abort-on-property-write':{
    var w=walk(window,a1);if(!w)break;
    try{Object.defineProperty(w[1],w[2],{get:function(){return undefined;},set:function(){throw new Error('[Bolt]');},configurable:true});}catch(e){}
    break;}
   case 'acs':case 'abort-current-script':case 'abort-current-inline-script':case 'acis':{
    // v1.4.37-beta72 (uBlock round) — the two-arg form (property chain +
    // inline-script needle: abort-current-inline-script('document.addEventListener',
    // 'history.pushState')): wrap the named function and throw while the
    // running inline script's text carries the needle, aborting that script
    // (uBO's own semantics — the upfilesgo.com wall defuser).
    if(a2){
     try{
      var wa=walk(window,a1);
      if(wa&&wa[1]&&typeof wa[1][wa[2]]==='function'){
       var ofn=wa[1][wa[2]],ndl=String(a2).toLowerCase();
       wa[1][wa[2]]=function(){
        try{var cs=document.currentScript;var tx=(cs&&cs.text)?cs.text:'';if(tx.toLowerCase().indexOf(ndl)>=0)throw new Error('[Bolt]');}catch(e){if(e&&e.message==='[Bolt]')throw e;}
        return ofn.apply(this,arguments);
       };
      }
     }catch(e){}
     break;
    }
    // the pragmatic leg: neuter INLINE + injected scripts whose text
    // matches the needle, at write time + through the observer
    var nd=a1.toLowerCase();
    if(nd){
     try{
      var dw=document.write,dl=document.writeln;
      document.write=function(s){try{if(typeof s==='string'&&s.toLowerCase().indexOf(nd)>=0)return;}catch(e){}return dw.call(document,s);};
      document.writeln=function(s){try{if(typeof s==='string'&&s.toLowerCase().indexOf(nd)>=0)return;}catch(e){}return dl.call(document,s);};
     }catch(e){}
     DOM.push(function(){try{
      var ss=document.getElementsByTagName('script');
      for(var k=0;k<ss.length;k++){try{if((ss[k].text||'').toLowerCase().indexOf(nd)>=0)ss[k].text='';}catch(e){}}
     }catch(e){}});
    }
    break;}
   case 'aeld':case 'addeventlistener-defuser':case 'prevent-addeventlistener':{
    var ty=a1.toLowerCase(),nd2=(a2||'').toLowerCase();
    var oe=EventTarget.prototype.addEventListener;
    EventTarget.prototype.addEventListener=function(t,f,o){
     try{
      if((!ty||t===ty)&&(!nd2||(String(f)+'').toLowerCase().indexOf(nd2)>=0))return;
     }catch(e){}
     return oe.call(this,t,f,o);
    };
    break;}
   case 'prevent-settimeout':case 'settimeout-defuser':{
    var stp=a1,std=a2,ot=window.setTimeout;
    window.setTimeout=function(f,ms){
     try{if(tmL(stp,std,f,ms))return 0;}catch(e){}
     return ot.apply(window,arguments);
    };
    break;}
   case 'prevent-setinterval':case 'setinterval-defuser':{
    var sip=a1,sid=a2,oi=window.setInterval;
    window.setInterval=function(f,ms){
     try{if(tmL(sip,sid,f,ms))return 0;}catch(e){}
     return oi.apply(window,arguments);
    };
    break;}
   case 'unhold-download':{
    // v1.4.37-beta72/73 (uBlock round 2) — THE DOWNLOAD-WAIT RELEASE: the
    // UpFiles wait/countdown library holds the download button with
    // data-held-by / data-hold-guard / aria-disabled; a blocked ad script
    // never releases it and the countdown holds it for seconds. The
    // ZincDrive/zdrive gateway hides/disables its button behind a 40 s
    // .download-file-timer countdown. Strip the holds, zero the timer
    // text (the site's own 1 s tick then unlocks its button) and enable
    // the download buttons at ready + after late inserts.
    var unhold=function(){try{
      var ht=document.documentElement;if(ht)try{ht.removeAttribute('data-hold-guard');}catch(e){}
      var es=document.querySelectorAll('[data-wait-for],[data-countdown-seconds],[data-held-by],[data-busy-by],[data-label-by],[aria-disabled="true"]');
      for(var k=0;k<es.length;k++){try{var el=es[k];
        el.removeAttribute('data-held-by');el.removeAttribute('data-busy-by');el.removeAttribute('data-label-by');
        el.removeAttribute('data-wait-for');el.removeAttribute('data-countdown-seconds');
        try{if(el.hasAttribute('data-countdown'))el.setAttribute('data-countdown','0');}catch(e){}
        el.removeAttribute('aria-disabled');
        if(el.tagName==='BUTTON'||el.tagName==='INPUT')el.disabled=false;
      }catch(e){}}
      var bs=document.querySelectorAll('button[type="submit"][disabled],input[type="submit"][disabled]');
      for(var k=0;k<bs.length;k++){try{bs[k].disabled=false;bs[k].removeAttribute('aria-disabled');}catch(e){}}
      var ts=document.querySelectorAll('.download-file-timer span,.download-timer span,.countdown-timer span,[data-countdown-seconds] span');
      for(var k=0;k<ts.length;k++){try{ts[k].textContent='0';}catch(e){}}
      var zs=document.querySelectorAll('#down_1Form button,#down_2Form button,.download-section-box button,.download-option button,.download-option input[type="submit"]');
      for(var k=0;k<zs.length;k++){try{var zb=zs[k];zb.disabled=false;zb.removeAttribute('disabled');zb.removeAttribute('aria-disabled');zb.removeAttribute('style');}catch(e){}}
      var zt=document.querySelectorAll('.download-file-timer');
      for(var k=0;k<zt.length;k++){try{zt[k].style.display='none';}catch(e){}}
    }catch(e){}};
    unhold();DOM.push(unhold);
    try{setTimeout(unhold,200);setTimeout(unhold,800);setTimeout(unhold,2000);setTimeout(unhold,5000);}catch(e){}
    break;}
   case 'fast-forward':case 'speed-up-timers':case 'bolt-fast-forward':{
    // v1.4.37-beta75 — THE TIME-WARP LEG (the wait wall, done natively):
    // the download-wait countdown is the page's OWN setTimeout/setInterval
    // chain (5 s, 40 s, 45 s...). Instead of stripping attributes or
    // killing timers — both of which leave the page in a broken state and
    // were the captcha wall's root cause — every long delay runs 40 ms for
    // the first 120 s of the document. The page's own state machine ticks
    // to its unlocked state at once, the captcha stays functional and the
    // wait is simply gone. Short delays (<1 s) are untouched so ordinary
    // UI, polls and animations behave exactly as before.
    // v1.4.37-beta79 — THE CAPTCHA SAFETY BELT (the beta78 field: the
    // captcha still did not show). Warping EVERY long timer also warps the
    // captcha widget's own refresh/poll chain, so the challenge never
    // paints. The warp now: (a) runs only for the first 30 s and at most
    // 40 timers, (b) stops for good once a captcha frame/box exists,
    // (c) never warps a callback whose source names a captcha/verify.
    (function(){
     var t0=Date.now(),n=0,stop=0;
     var KEY=/captcha|recaptcha|hcaptcha|turnstile|challenge|verify|token/i;
     function inCaptcha(){
      try{return !!document.querySelector(
       'iframe[src*="captcha"],iframe[src*="challenge"],iframe[src*="turnstile"],'
       +'.g-recaptcha,.h-captcha,.cf-turnstile');}catch(e){return false;}
     }
     function warp(f,ms){try{
      ms=Number(ms);
      if(!isFinite(ms)||ms<1000)return ms;
      if(stop||n>=40||Date.now()-t0>30000)return ms;
      if(inCaptcha()){stop=1;return ms;}
      if(f&&typeof f==='string'&&KEY.test(f))return ms;
      n++;return 40;
     }catch(e){return ms;}}
     var ofs=window.setTimeout;
     if(ofs)window.setTimeout=function(f,ms){try{var a=Array.prototype.slice.call(arguments);a[1]=warp(f,ms);return ofs.apply(window,a);}catch(e){return ofs.apply(window,arguments);}};
     var ofi=window.setInterval;
     if(ofi)window.setInterval=function(f,ms){try{var a=Array.prototype.slice.call(arguments);a[1]=warp(f,ms);return ofi.apply(window,a);}catch(e){return ofi.apply(window,arguments);}};
    })();
    break;}
   case 'nofetch-if':case 'no-fetch-if':case 'prevent-fetch':case 'trusted-prevent-fetch':{
    // v1.4.37-beta72/73 (uBlock round) — the AdGuard prevent-fetch form:
    // a "mode:no-cors" pattern matches the fetch init's mode; a URL
    // pattern/regex matches the URL. A hit answers a synthetic empty
    // Response (never a rejection — a rejection is itself an adblock
    // signal: the upfilesgo.com detector and zdrive's adsbygoogle probe,
    // which calls fetch(new Request(url)) so the URL is u.url, not u).
         (function(p1,raw){
     var of=window.fetch;
     if(!of)return;
     window.fetch=function(u,o){
      try{
       var uu=(u&&typeof u==='object'&&u.url)?u.url:String(u||'');
       var mode=p1.indexOf('mode:')===0?p1.slice(5):null;
       var mo=(o&&o.mode)||(u&&typeof u==='object'&&u.mode)||'';
       var mm=mode?String(mo).toLowerCase()===mode:(!p1||hit(raw,uu));
       // v1.4.37-beta75 — THE SAME-ORIGIN TRUTH (the captcha corpse): a
       // mode-only fake answers EVERY no-cors call, and a file host's own
       // captcha/verify fetch is one of them — the server then never sees
       // the answer and reports "captcha wrong" forever. A pattern that
       // does not name a host never answers the site's own origin, and a
       // request that carries a body (a POST/verify) is never faked.
       if(mm&&!raw||mm&&raw.indexOf('mode:')===0){
        try{if(o&&o.method&&String(o.method).toUpperCase()!=='GET')mm=false;}catch(e){}
        try{var au=new URL(uu,location.href);if(au.origin===location.origin)mm=false;}catch(e){}
        // v1.4.37-beta79 — never fake a verification/captcha call and
        // never fake anything while a captcha widget is on the page.
        try{if(/captcha|recaptcha|hcaptcha|turnstile|challenge|verify|token/i.test(uu))mm=false;}catch(e){}
        try{if(document.querySelector('iframe[src*="captcha"],iframe[src*="challenge"],iframe[src*="turnstile"],.g-recaptcha,.h-captcha,.cf-turnstile'))mm=false;}catch(e){}
       }
       if(mm){
        try{return Promise.resolve(new Response('',{status:200,headers:{'Content-Type':'text/plain'}}));}catch(e){}
        return Promise.resolve({ok:true,status:200,type:'opaque',text:function(){return Promise.resolve('');},json:function(){return Promise.reject(new Error('x'));},arrayBuffer:function(){return Promise.resolve(new ArrayBuffer(0));}});
       }
      }catch(e){}
      return of.call(window,u,o);
     };
    })((a1||'').toLowerCase(),a1);
    break;}
   case 'prevent-element-src-loading':case 'trusted-prevent-element-src-loading':{
    // v1.4.37-beta72 (uBlock round) — AdGuard's element-src block: a
    // matching tag whose src matches the pattern/regex never gets the src.
    // Covers scripts created through createElement + the live DOM pass.
    var tg=(a1||'').slice(0,7).toLowerCase();
    try{
     var oct=document.createElement;
     document.createElement=function(t){var el=oct.apply(document,arguments);try{if(String(t).toLowerCase()===tg){var osa=el.setAttribute;el.setAttribute=function(nm,vu){try{if(String(nm).toLowerCase()==='src'&&hit(a2,String(vu)))return;}catch(e){}return osa.apply(this,arguments);};}}catch(e){}return el;};
    }catch(e){}
    try{
     if(tg==='script'&&window.HTMLScriptElement){var dsc=Object.getOwnPropertyDescriptor(HTMLScriptElement.prototype,'src');if(dsc&&dsc.set){Object.defineProperty(HTMLScriptElement.prototype,'src',{get:dsc.get,set:function(v){try{if(hit(a2,String(v)))return;}catch(e){}dsc.set.call(this,v);},configurable:true});}}
    }catch(e){}
    DOM.push(function(){try{var es=document.querySelectorAll(tg+'[src]');for(var k=0;k<es.length;k++){try{if(hit(a2,es[k].getAttribute('src')||''))es[k].removeAttribute('src');}catch(e){}}}catch(e){}});
    break;}
   case 'prevent-eval-if':{
    var nd2=(a1||'').toLowerCase(),oe2=window.eval;
    window.eval=function(s){try{if(nd2&&hit(a1,String(s)))throw new Error('[Bolt]');}catch(e){if(e&&e.message==='[Bolt]')throw e;}
     if(!oe2)return undefined;return oe2.call(window,s);
    };
    break;}
   case 'noeval':{
    window.eval=function(){throw new Error('[Bolt]');};
    break;}
   case 'noeval-if':{
    var nd2=(a1||'').toLowerCase(),oe2=window.eval;
    window.eval=function(s){
     try{if(nd2&&(String(s)).toLowerCase().indexOf(nd2)>=0)throw new Error('[Bolt]');}catch(e){}
     if(!oe2)return undefined;return oe2.call(window,s);
    };
    break;}
   case 'nowebrtc':{
    window.RTCPeerConnection=undefined;window.webkitRTCPeerConnection=undefined;
    break;}
   case 'window.open-defuser':case 'nopop':{
    window.open=function(){return null;};
    break;}
   case 'noopfn':case 'noopfuncif':{
    var w=a1?walkC(a1):null;
    if(w)try{w[1][w[2]]=function(){};}catch(e){}
    break;}
   case 'set-attr':case 'trusted-set-attr':{
    DOM.push(function(){try{var es=document.querySelectorAll(a1);for(var k=0;k<es.length;k++)try{es[k].setAttribute(a2,a3);}catch(e){}}catch(e){}});
    break;}
   case 'remove-attr':{
    var as=a1.indexOf(' ')>0?a1.split(' '):[a1];
    DOM.push(function(){try{var es=document.querySelectorAll(a2);for(var k=0;k<es.length;k++)for(var q=0;q<as.length;q++)try{es[k].removeAttribute(as[q]);}catch(e){}}catch(e){}});
    break;}
   case 'remove-class':case 'add-class':case 'toggle-class':{
    var cls=a1.indexOf(' ')>0?a1.split(' '):[a1];
    var add=n==='add-class';
    DOM.push(function(){try{var es=document.querySelectorAll(a2);for(var k=0;k<es.length;k++)for(var q=0;q<cls.length;q++)try{if(add)es[k].classList.add(cls[q]);else if(n==='toggle-class')es[k].classList.toggle(cls[q]);else es[k].classList.remove(cls[q]);}catch(e){}}catch(e){}});
    break;}
   case 'no-window-open-if':case 'nowoif':case 'prevent-window-open':{
    var ow=window.open;
    if(!a1||a1==='*'){window.open=function(){return null;};break;}
    window.open=function(u){try{if(hit(a1,String(u||'')))return null;}catch(e){}return ow?ow.apply(window,arguments):null;};
    break;}
   case 'no-settimeout-if':case 'nostif':{
    var nstp=a1,nstd=a2,ost=window.setTimeout;
    window.setTimeout=function(f,ms){try{if(tmL(nstp,nstd,f,ms))return 0;}catch(e){}return ost.apply(window,arguments);};
    break;}
   case 'no-setinterval-if':case 'nosiif':{
    var nsip=a1,nsid=a2,osi=window.setInterval;
    window.setInterval=function(f,ms){try{if(tmL(nsip,nsid,f,ms))return 0;}catch(e){}return osi.apply(window,arguments);};
    break;}
   case 'no-requestanimationframe-if':case 'norafif':{
    var orf=window.requestAnimationFrame;
    if(orf)window.requestAnimationFrame=function(f){try{if(a1&&hit(a1,String(f)))return 0;}catch(e){}return orf.call(window,f);};
    break;}
   case 'no-xhr-if':case 'prevent-xhr':{
    try{
     var xo=XMLHttpRequest.prototype.open;
     XMLHttpRequest.prototype.open=function(m,u){try{this.__boltX=(a1&&hit(a1,String(u||'')));}catch(e){}return xo.apply(this,arguments);};
     var xs=XMLHttpRequest.prototype.send;
     XMLHttpRequest.prototype.send=function(){try{if(this.__boltX){var self=this;setTimeout(function(){try{self.readyState=4;self.status=0;self.responseText='';self.response='';if(typeof self.onerror==='function')self.onerror();if(typeof self.onreadystatechange==='function')self.onreadystatechange();}catch(e){}},0);return;}}catch(e){}return xs.apply(this,arguments);};
    }catch(e){}
    break;}
   case 'remove-cookie':case 'cookie-remover':{
    var clrc=function(){try{
      var cs=document.cookie?document.cookie.split(';'):[];
      for(var k=0;k<cs.length;k++){
        var nm=cs[k].split('=')[0].trim();
        if(!a1||hit(a1,nm)){
          var ps=location.pathname.split('/');
          for(var q=0;q<ps.length;q++){
            var pth=ps.slice(0,q+1).join('/')||'/';
            document.cookie=nm+'=; expires=Thu, 01 Jan 1970 00:00:00 GMT; path='+pth;
          }
        }
      }
    }catch(e){}};
    clrc();DOM.push(clrc);setTimeout(clrc,1500);setTimeout(clrc,5000);
    break;}
   case 'set-cookie':case 'trusted-set-cookie':{
    try{document.cookie=a1;}catch(e){}
    break;}
   case 'set-cookie-reload':{
    try{document.cookie=a1;}catch(e){}
    DOM.push(function(){try{if(!window.__boltCr){window.__boltCr=1;location.reload();}}catch(e){}});
    break;}
   case 'set-local-storage-item':case 'trusted-set-local-storage-item':case 'set-session-storage-item':{
    try{var st=n.indexOf('session')>=0?window.sessionStorage:window.localStorage;if(st){if(a2==='remove')st.removeItem(a1);else st.setItem(a1,a2);}}catch(e){}
    break;}
   case 'href-sanitizer':{
    DOM.push(function(){try{var es=document.querySelectorAll(a1||'a[href]');for(var k=0;k<es.length;k++){try{var h=es[k].getAttribute('href')||'';var m=h.match(/[?&](?:url|u|to|target|redirect|r)=([^&]+)/i);if(m){var d=decodeURIComponent(m[1]);if(/^https?:/i.test(d))es[k].setAttribute('href',d);}}catch(e){}}}catch(e){}});
    break;}
   case 'json-prune':case 'json-edit':case 'json-prune-fetch-response':case 'json-prune-xhr-response':case 'json-edit-fetch-response':case 'json-edit-fetch-request':case 'json-edit-xhr-response':case 'jsonl-edit-xhr-response':case 'trusted-json-edit-fetch-response':case 'trusted-json-edit-fetch-request':{
    try{
     var oj=JSON.parse;var props=(a1||'').split(' ');
     var prune=function(o){try{if(o&&typeof o==='object'&&props.length){for(var kk in o){try{if(o.hasOwnProperty(kk)&&hit(props.join(' '),kk)){try{delete o[kk];}catch(e){}continue;}}catch(e){}if(o[kk]&&typeof o[kk]==='object')prune(o[kk]);}}}catch(e){}};
     JSON.parse=function(){var r=oj.apply(JSON,arguments);try{prune(r);}catch(e){}return r;};
    }catch(e){}
    break;}
   case 'remove-node-text':case 'rmnt':{
    DOM.push(function(){try{if(!document.body||!document.createTreeWalker)return;var w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);var nn;while((nn=w.nextNode())){try{if(a1&&hit(a1,nn.nodeValue)&&(!a2||(nn.parentElement&&nn.parentElement.matches&&nn.parentElement.matches(a2))))nn.nodeValue='';}catch(e){}}}catch(e){}});
    break;}
   case 'replace-node-text':case 'rpnt':case 'trusted-replace-node-text':{
    DOM.push(function(){try{if(!document.body||!document.createTreeWalker)return;var w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);var nn;while((nn=w.nextNode())){try{if(a1&&hit(a1,nn.nodeValue))nn.nodeValue=(a2||'');}catch(e){}}}catch(e){}});
    break;}
   case 'nano-sib':case 'nano-stb':{
    try{if(!window.nano){window.nano={};}try{window.nano.emit=function(){};window.nano.on=function(){};}catch(e){}}catch(e){}
    break;}
   case 'nobab':case 'nofab':{
    try{var objs=['blockAdBlock','fuckAdBlock'];for(var oi=0;oi<objs.length;oi++){var ob=window[objs[oi]];if(ob){try{ob.onDetected=function(){};ob.onNotDetected=function(){};ob.on=function(){};ob.setOption=function(){};ob.check=function(){};ob.emitEvent=function(){};}catch(e){}}}}catch(e){}
    break;}
   case 'popads':case 'popads-dummy':{
    try{if(!window.PopAds){window.PopAds=function(){};}try{window.PopAds.prototype={};}catch(e){}}catch(e){}
    break;}
   case 'disable-newtab-links':{
    try{document.addEventListener('click',function(ev){try{var el=ev.target;while(el&&el.tagName!=='A')el=el.parentElement;if(el)el.removeAttribute('target');}catch(e){}},true);}catch(e){}
    break;}
   case 'refresh-defuser':{
    DOM.push(function(){try{var ms=document.querySelectorAll('meta[http-equiv="refresh" i]');for(var k=0;k<ms.length;k++)ms[k].remove();}catch(e){}});
    break;}
   case 'prevent-innerhtml':{
    try{var dsc=Object.getOwnPropertyDescriptor(Element.prototype,'innerHTML');if(dsc&&dsc.set){Object.defineProperty(Element.prototype,'innerHTML',{get:dsc.get,set:function(v){try{if(a1&&hit(a1,String(v)))return;}catch(e){}return dsc.set.call(this,v);},configurable:true});}}catch(e){}
    break;}
  }
 }catch(e){}
}
function domPass(){try{for(var i=0;i<DOM.length;i++)DOM[i]();}catch(e){}}
function ready(){try{domPass();}catch(e){}}
if(document.readyState==='loading'){try{document.addEventListener('DOMContentLoaded',ready);}catch(e){}}
else ready();
try{
 var t0=Date.now();
 // v1.4.37-beta64 — THE STREAMING THROTTLE (the scriptlet family's domPass
 // sweep): the old observer ran domPass on EVERY mutation batch — a
 // per-token scriptlet re-pass on a streaming SPA. THE LAW NOW: one
 // trailing pass per ~500 ms window (the timer re-arms on every batch;
 // the pass always lands 500 ms after the last one); the empty-list and
 // the 10 s retirement laws ride INSIDE the pass, unchanged.
 var tm=null;
 var mo=new MutationObserver(function(){
  if(tm)clearTimeout(tm);
  tm=setTimeout(function(){
   if(DOM.length===0){try{mo.disconnect();}catch(e){}return;}
   if(Date.now()-t0>10000){try{mo.disconnect();}catch(e){}return;}
   try{domPass();}catch(e){}
  },500);
 });
 mo.observe(document.documentElement||document,{childList:true,subtree:true});
}catch(e){}
}catch(e){}})();
