/*!Bolt WebAuthn Bootstrap v2 (v1.4.32). MIT*/
;(function(){
if(window.__BOLT_WEBAUTHN_BOOT__){return}
window.__BOLT_WEBAUTHN_BOOT__=1
var q=[],asked=false,tries=0,dead=false
window.__BOLT_WEBAUTHN_PENDING=q
function rb(v){return new DOMException(v||'bridge-gone','NotAllowedError')}
function req(){try{if(window.Bolt&&Bolt.passkeyLoad){Bolt.passkeyLoad();return}}catch(e){}
 if(++tries>=10){dead=true;while(q.length){try{q.pop().reject(rb())}catch(e){}}return}
 setTimeout(req,300)}
function park(k,o){
 if(dead){return Promise.reject(rb())}
 if(!window.__BOLT_WEBAUTHN_FULL__&&!asked){asked=true;req()}
 return new Promise(function(res,rej){
  var e={kind:k,options:o,resolve:res,reject:rej}
  q.push(e)
  setTimeout(function(){var i=q.indexOf(e);if(i>=0){q.splice(i,1);rej(rb('timeout'))}},20000)
 })
}
function b64(s){s=String(s).replace(/-/g,'+').replace(/_/g,'/');while(s.length%4){s+='='}var b=atob(s),o=new Uint8Array(b.length);for(var i=0;i<b.length;i++){o[i]=b.charCodeAt(i)}return o.buffer}
function cpy(o){return Object.assign({},o)}
function cred(c){var y=cpy(c);y.id=b64(c.id);return y}
function obj(i){var o=typeof i==='string'?JSON.parse(i):i;if(!o||typeof o!=='object'){throw new TypeError('bad options')}return o}
function parseC(i){var o=obj(i),u=o.user||{},x={rp:cpy(o.rp||{}),user:{id:b64(u.id),name:u.name,displayName:u.displayName},challenge:b64(o.challenge),pubKeyCredParams:(o.pubKeyCredParams||[]).map(cpy)};if(o.timeout!=null)x.timeout=o.timeout;if(o.excludeCredentials)x.excludeCredentials=o.excludeCredentials.map(cred);if(o.authenticatorSelection)x.authenticatorSelection=cpy(o.authenticatorSelection);if(o.attestation!=null)x.attestation=o.attestation;if(o.extensions)x.extensions=cpy(o.extensions);return x}
function parseR(i){var o=obj(i),x={challenge:b64(o.challenge)};if(o.timeout!=null)x.timeout=o.timeout;if(o.rpId!=null)x.rpId=o.rpId;if(o.allowCredentials)x.allowCredentials=o.allowCredentials.map(cred);if(o.userVerification!=null)x.userVerification=o.userVerification;if(o.extensions)x.extensions=cpy(o.extensions);return x}
var P=null;try{P=window.PublicKeyCredential}catch(e){}
if(!P){P=function PKC(){};try{window.PublicKeyCredential=P}catch(e){}}
function st(n,f){try{if(!P[n]){Object.defineProperty(P,n,{value:f,writable:true,configurable:true})}}catch(e){}}
function YES(){return Promise.resolve(!0)}
st('isUserVerifyingPlatformAuthenticatorAvailable',YES)
st('isPasskeyPlatformAuthenticatorAvailable',YES)
st('isConditionalMediationAvailable',YES)
st('getClientCapabilities',function(){return Promise.resolve({conditionalCreate:false,conditionalGet:true,hybridTransport:true,passkeyPlatformAuthenticator:true,userVerifyingPlatformAuthenticator:true,relatedOrigins:false,signalAllAcceptedCredentials:true,signalCurrentUserDetails:true,signalUnknownCredential:true})})
st('parseCreationOptionsFromJSON',parseC)
st('parseRequestOptionsFromJSON',parseR)
try{if(navigator.credentials){navigator.credentials.create=function(o){return park('create',o)};navigator.credentials.get=function(o){return park('get',o)}}}catch(e){}
})()
/*!Bolt Desktop Viewport Start (v1.4.35). MIT*/
;(function(){
if(window.__BOLT_DW_START__){return}
window.__BOLT_DW_START__=1
var ua=navigator.userAgent||''
if(ua.indexOf('Windows NT')===-1&&ua.indexOf('Macintosh')===-1){return}
if(ua.indexOf('Mobile')!==-1){return}
var DW_W=1280
function isVp(n){try{return n&&n.nodeType===1&&n.tagName==='META'&&(n.getAttribute('name')||'').toLowerCase()==='viewport'}catch(e){return false}}
function force(m){try{var c=m.getAttribute('content')||'';var w=/width\s*=\s*([\d.]+)/.exec(c);if(w&&parseFloat(w[1])>=1024)return;m.setAttribute('content','width='+DW_W)}catch(e){}}
function sweep(){try{var ms=document.querySelectorAll('meta[name="viewport" i],meta[name=viewport]');for(var i=0;i<ms.length;i++)force(ms[i]);if(!ms.length){var hd=document.head||document.documentElement;if(hd){var m=document.createElement('meta');m.setAttribute('name','viewport');m.setAttribute('content','width='+DW_W);hd.appendChild(m)}}}catch(e){}}
function start(){sweep();try{var root=document.documentElement;if(root){var obs=new MutationObserver(function(muts){try{for(var i=0;i<muts.length;i++){var mu=muts[i];if(mu.type==='attributes'){if(isVp(mu.target))force(mu.target);continue}var added=mu.addedNodes;for(var j=0;j<added.length;j++){var n=added[j];if(!n||n.nodeType!==1)continue;if(n.tagName==='META'){if(isVp(n))force(n)}else if(n.tagName==='HEAD'){sweep()}}}}catch(e){}});obs.observe(root,{childList:true,subtree:true,attributes:true,attributeFilter:['content','name']})}}catch(e){}}
if(document.documentElement){start()}else{document.addEventListener('readystatechange',function(){if(document.documentElement)start()})}
document.addEventListener('DOMContentLoaded',sweep)
window.addEventListener('pageshow',sweep)
})()
