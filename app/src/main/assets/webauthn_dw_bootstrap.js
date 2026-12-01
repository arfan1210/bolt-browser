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
