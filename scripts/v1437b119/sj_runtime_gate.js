#!/usr/bin/env node
// sj_runtime_gate.js — v1.4.37-beta119 (zai-A) — THE SCRIPTLET RUNTIME
// BEHAVIOUR GATE (the owner's corpse: "the ultra adblock does not let
// YouTube load").
//
// The engine's uBO scriptlet runtime is a JavaScript template inside
// FilterEngine.java (SCRIPTLET_JS_TEMPLATE). This gate extracts THE
// template from the given source tree, fills its rule table the way
// scriptletJs() does, runs it in a minimal stub DOM and asserts the laws
// the YouTube corpse taught — on BEHAVIOUR, not on source text:
//
//   L1  trusted-prevent-dom-bypass WRAPS the named method: every call goes
//       through untouched (same return value, same DOM effect, nothing
//       thrown) — it is never an abort-on-property-read;
//   L2  it closes the embedded-context bypass the uBlock rule exists for:
//       an iframe/frame/object the call inserts whose window is about:blank
//       or the page's own origin receives the PARENT's named properties;
//       a cross-origin frame is left alone; the call itself never fails;
//   L3  set-constant on a deep chain: the page ALWAYS gets back the object
//       it assigned (identity), nothing is fabricated before the page
//       builds it, and only the FINAL key is pinned — however late the page
//       builds the links (uBO's trapChain shape);
//   L4  the beta72/73 late-assignment shape (one link below the trapped
//       one — upfilesgo's window.vhit = {detectAdblock}) still works;
//   L5  a chain that already exists at document start is pinned directly;
//   L6  abort-on-property-read still aborts (the fix moved one name out of
//       that arm; the arm itself is unchanged);
//   L7  the wrapper is indistinguishable from the native method (name,
//       length, source — directly and through Function.prototype.toString;
//       uBO's proxyToStringFn cloak); unrelated functions keep their source.
//
// usage: node scripts/v1437b119/sj_runtime_gate.js <repo root>
// exit 0 = every law holds, 1 = a law is broken (the line names it).
'use strict';
const fs = require('fs');
const path = require('path');
const vm = require('vm');

const root = process.argv[2] || '.';
const src = fs.readFileSync(path.join(root,
  'app/src/main/java/com/bolt/browser/adblock/FilterEngine.java'), 'utf8');

// ---- the template, exactly as the engine emits it ----------------------
const head = src.indexOf('SCRIPTLET_JS_TEMPLATE = """');
if (head < 0) { console.log('FAIL L0: SCRIPTLET_JS_TEMPLATE not found'); process.exit(1); }
const body0 = src.indexOf('\n', head) + 1;
const tail = src.indexOf('\n"""', body0);
if (tail < 0) { console.log('FAIL L0: the template never closes'); process.exit(1); }
const template = src.slice(body0, tail + 1);
// the engine's own serializer for a rule table (scriptletJs(): single-
// quoted, ' \ and newline escaped)
const jsq = s => String(s).replace(/\\/g, '\\\\').replace(/'/g, "\\'").replace(/\n/g, '\\n');
const table = rules => '[' + rules.map(r => '[' + r.map(x => "'" + jsq(x) + "'").join(',') + ']').join(',') + ']';
const payloadFor = rules => template.replace('__RULES__', table(rules));

// ---- a minimal stub DOM -------------------------------------------------
class Node {
  constructor(name) { this.nodeName = name; this.childNodes = []; this.parentNode = null; }
  appendChild(c) { c.parentNode = this; this.childNodes.push(c); return c; }
  querySelectorAll() { return []; }
}
class HTMLElement extends Node { constructor(n) { super(n || 'DIV'); this.style = {}; } setAttribute() {} removeAttribute() {} }
class HTMLIframeElement extends HTMLElement { constructor() { super('IFRAME'); this.contentWindow = null; } }
class DocumentFragment extends Node { constructor() { super('#document-fragment'); } }
// an embedded context window: String(win) is "[object Window]", like a real one
function embeddedWindow(href) {
  return { toString() { return '[object Window]'; }, location: { href } };
}
function makeWorld(rules, pre) {
  const documentElement = new HTMLElement('HTML');
  const document = new Node('#document');
  document.documentElement = documentElement;
  document.readyState = 'loading';
  document.listeners = {};
  document.addEventListener = function (t, f) { (this.listeners[t] || (this.listeners[t] = [])).push(f); };
  document.getElementById = () => null;
  document.createElement = t => t === 'iframe' ? new HTMLIframeElement() : new HTMLElement(t);
  document.getElementsByTagName = () => [];
  document.createTreeWalker = () => ({ nextNode() { return null; } });
  document.querySelectorAll = () => [];
  document.querySelector = () => null;
  class MutationObserver { constructor(cb) { this.cb = cb; } observe() {} disconnect() {} }
  const world = {
    document, Node, HTMLElement, HTMLIframeElement, DocumentFragment, MutationObserver,
    location: { href: 'https://www.youtube.com/' },
    JSON, Object, Array, String, Number, Math, Error, TypeError, RegExp, Promise, undefined_: undefined,
    setTimeout, clearTimeout,
    console,
  };
  world.window = world;
  world.self = world;
  const payload = payloadFor(rules);
  world.__payloadBytes = payload.length;
  if (pre) pre(world);
  vm.runInNewContext(payload, world, { filename: 'bolt-scriptlets.js' });
  return world;
}

// ---- the laws ------------------------------------------------------------
let failed = 0, held = 0;
function law(id, what, fn) {
  try { fn(); held++; console.log('PASS ' + id + ' ' + what); }
  catch (e) { failed++; console.log('FAIL ' + id + ' ' + what + ' — ' + (e && e.message)); }
}
function assert(c, m) { if (!c) throw new Error(m || 'assertion failed'); }
const throwsBolt = fn => { try { fn(); } catch (e) { return String(e && e.message) === '[Bolt]'; } return false; };

// L1 + L2: the wrapper
{
  const w = makeWorld([['trusted-prevent-dom-bypass', 'Node.prototype.appendChild', 'fetch']]);
  const NP = w.Node.prototype;
  law('L1a', 'appendChild is still a callable method (not a throwing getter)', () => {
    assert(typeof NP.appendChild === 'function', 'typeof ' + typeof NP.appendChild);
    const d = Object.getOwnPropertyDescriptor(NP, 'appendChild');
    assert(d && typeof d.value === 'function', 'appendChild is an accessor, not a method');
  });
  law('L1b', 'an ordinary append goes through: same child returned, same parent, nothing thrown', () => {
    const p = new w.HTMLElement('DIV'), c = new w.HTMLElement('SPAN');
    const r = p.appendChild(c);
    assert(r === c, 'return value is not the child');
    assert(c.parentNode === p, 'child not attached');
    assert(p.childNodes.length === 1, 'child not in the list');
  });
  law('L2a', 'an about:blank iframe inserted by the call receives the PARENT fetch', () => {
    w.fetch = function patchedFetch() { return 'patched'; };
    const p = new w.HTMLElement('DIV'), f = new w.HTMLIframeElement();
    const embedded = Object.assign(embeddedWindow('about:blank'), { fetch: () => 'pristine' });
    f.contentWindow = embedded;
    p.appendChild(f);
    assert(embedded.fetch === w.fetch, 'the embedded fetch was not delegated');
  });
  law('L2b', 'a same-origin iframe is delegated; a cross-origin one is left alone and the call still returns', () => {
    w.fetch = function BoltFetch() {};
    const p = new w.HTMLElement('DIV');
    const same = new w.HTMLIframeElement(), cross = new w.HTMLIframeElement();
    const sw = Object.assign(embeddedWindow('https://www.youtube.com/'), { fetch: 'embedded' });
    const cw = { toString() { return '[object Window]'; }, get location() { throw new Error('SecurityError'); }, fetch: 'embedded' };
    same.contentWindow = sw; cross.contentWindow = cw;
    assert(p.appendChild(same) === same, 'same-origin call failed');
    assert(sw.fetch === w.fetch, 'same-origin fetch not delegated');
    assert(p.appendChild(cross) === cross, 'cross-origin call threw');
    assert(cw.fetch === 'embedded', 'cross-origin frame was touched');
  });
  law('L2c', 'an iframe nested inside a DocumentFragment argument is found too', () => {
    w.fetch = function patchedFetch() {}
    const frag = new w.DocumentFragment(), f = new w.HTMLIframeElement();
    const embedded = Object.assign(embeddedWindow('about:blank'), { fetch: 'pristine' });
    f.contentWindow = embedded;
    frag.querySelectorAll = () => [f];
    new w.HTMLElement('DIV').appendChild(frag);
    assert(embedded.fetch === w.fetch, 'nested iframe not delegated');
  });
  law('L2d', 'several target chains (space separated) are each delegated', () => {
    const w2 = makeWorld([['trusted-prevent-dom-bypass', 'Node.prototype.appendChild', 'fetch XMLHttpRequest.prototype']]);
    const p = new w2.HTMLElement('DIV'), f = new w2.HTMLIframeElement();
    const embedded = Object.assign(embeddedWindow('about:blank'), { XMLHttpRequest: { prototype: 'embedded' } });
    f.contentWindow = embedded;
    w2.fetch = 'parent-fetch'; w2.XMLHttpRequest = { prototype: 'parent-xhr' };
    p.appendChild(f);
    assert(embedded.fetch === 'parent-fetch' && embedded.XMLHttpRequest.prototype === 'parent-xhr', 'chain delegation incomplete');
  });
  law('L2e', 'with no target the embedded element hands out the parent context while same-origin', () => {
    const w3 = makeWorld([['trusted-prevent-dom-bypass', 'Node.prototype.appendChild', '']]);
    const p = new w3.HTMLElement('DIV'), f = new w3.HTMLIframeElement();
    const real = embeddedWindow('about:blank');
    f.contentWindow = real;
    p.appendChild(f);
    // (inside Node's vm the context's global and the sandbox are two faces
    // of one global — read the page-facing one from inside the context)
    const pageGlobal = vm.runInNewContext('window', w3);
    assert(f.contentWindow === pageGlobal, 'contentWindow is not the parent context');
    const far = embeddedWindow('https://other.example/');
    far.location = { get href() { throw new Error('SecurityError'); } };
    const g = new w3.HTMLIframeElement(); g.contentWindow = far;
    new w3.HTMLElement('DIV').appendChild(g);
    assert(g.contentWindow === far, 'a cross-origin frame did not get its own window back');
  });
}
// L3: set-constant on a deep chain (AdGuard Base's YouTube rule)
{
  const w = makeWorld([['set-constant', 'ytcfg.data_.EXPERIMENT_FLAGS.web_streaming_watch', 'false']]);
  let page, flags;
  law('L3a', 'nothing is fabricated before the page assigns', () => {
    assert(w.ytcfg === undefined, 'window.ytcfg is ' + typeof w.ytcfg + ' before any assignment');
  });
  law('L3b', 'the page gets back the object it assigned — ytcfg.set is a function', () => {
    page = { set() { return 'set'; }, get() { return 'get'; }, data_: {} };
    w.ytcfg = page;
    assert(w.ytcfg === page, 'window.ytcfg is not the page object');
    assert(w.ytcfg.set() === 'set' && w.ytcfg.get() === 'get', 'ytcfg.set/get are not the page functions');
    assert(page.data_.EXPERIMENT_FLAGS === undefined, 'EXPERIMENT_FLAGS was fabricated');
  });
  law('L3c', 'only the FINAL key is pinned, on the object the page itself assigned', () => {
    flags = { web_streaming_watch: true, other_flag: 1 };
    page.data_.EXPERIMENT_FLAGS = flags;
    assert(page.data_.EXPERIMENT_FLAGS === flags, 'the flags object was replaced');
    assert(flags.web_streaming_watch === false, 'web_streaming_watch is ' + flags.web_streaming_watch);
    assert(flags.other_flag === 1, 'a neighbouring flag was touched');
    flags.web_streaming_watch = true;
    assert(flags.web_streaming_watch === false, 'a later write moved the constant');
  });
  law('L3d', 'a chain built link by link, late, is pinned at its end and nowhere else', () => {
    const w2 = makeWorld([['set-constant', 'a.b.c.d', 'noopFunc']]);
    assert(w2.a === undefined, 'a fabricated');
    w2.a = { x: 1 }; const b = { y: 2 }; w2.a.b = b; const c = { z: 3 }; b.c = c;
    assert(w2.a.x === 1 && w2.a.b === b && b.c === c && c.z === 3, 'an identity was lost');
    assert(typeof c.d === 'function' && c.d() === undefined, 'd is not the noop function');
  });
  law('L3e', 'a primitive assigned over the chain is given back unchanged', () => {
    const w3 = makeWorld([['set-constant', 'p.q.r', 'false']]);
    w3.p = 'text';
    assert(w3.p === 'text', 'primitive replaced');
    w3.p = { q: {} };
    w3.p.q.r = true;
    assert(w3.p.q.r === false, 'final key not pinned after a primitive round-trip');
  });
}
// L4: the beta72/73 late-assignment shape (upfilesgo) — unchanged
{
  const w = makeWorld([['set-constant', 'vhit.detectAdblock', 'noopFunc']]);
  law('L4', 'window.vhit = {...} keeps the page object, other keys intact, detectAdblock neutralised', () => {
    const page = { detectAdblock() { return 'real'; }, other: 1 };
    w.vhit = page;
    assert(w.vhit === page && page.other === 1, 'identity or a sibling key lost');
    const r = page.detectAdblock();
    assert(r instanceof Promise, 'detectAdblock did not answer the bolt Promise');
    return r.then(v => { if (v !== false) throw new Error('resolved ' + v); });
  });
}
// L5: a chain that exists at document start
{
  const foo = { bar: 7, other: 2 }, top = { level: 0, other: 3 };
  const w = makeWorld([['set-constant', 'foo.bar', 'undefined'], ['set-constant', 'top.level', '1']],
    world => { world.foo = foo; world.top = top; });
  law('L5', 'chains that exist at document start are pinned directly, siblings untouched', () => {
    assert(w.foo === foo && foo.bar === undefined && foo.other === 2, 'foo.bar not pinned (bar=' + foo.bar + ')');
    assert(w.top === top && top.level === '1' && top.other === 3, 'top.level is ' + top.level);
  });
}
// L6: abort-on-property-read itself is untouched
{
  const w = makeWorld([['abort-on-property-read', 'baz.qux']], world => { world.baz = { other: 1 }; });
  law('L6', 'abort-on-property-read still throws [Bolt] on read', () => {
    assert(throwsBolt(() => w.baz.qux), 'the read did not throw [Bolt]');
    assert(w.baz.other === 1, 'a sibling key was touched');
  });
}
// L7: the wrapper is indistinguishable from the native method (uBO's cloak)
{
  const pristine = String(Node.prototype.appendChild);
  const w = makeWorld([['trusted-prevent-dom-bypass', 'Node.prototype.appendChild', 'fetch']]);
  law('L7a', 'the wrapper reads native — name, length, and source directly and via Function.prototype.toString', () => {
    const direct = vm.runInNewContext('String(Node.prototype.appendChild)', w);
    const viaFt = vm.runInNewContext('Function.prototype.toString.call(Node.prototype.appendChild)', w);
    assert(direct === pristine, 'direct source: ' + direct.slice(0, 70));
    assert(viaFt === pristine, 'source via Function.prototype.toString: ' + viaFt.slice(0, 70));
    const meta = vm.runInNewContext('Node.prototype.appendChild.name + "/" + Node.prototype.appendChild.length', w);
    assert(meta === 'appendChild/1', 'name/length: ' + meta);
  });
  law('L7b', 'every other function keeps its own source; the cloak itself reads native', () => {
    const other = vm.runInNewContext('String(function foo(){return 1;})', w);
    assert(other === 'function foo(){return 1;}', 'an unrelated function was cloaked: ' + other);
    const nativeFt = vm.runInNewContext('String(Function.prototype.toString)', {});
    const cloakedFt = vm.runInNewContext('String(Function.prototype.toString)', w);
    assert(cloakedFt === nativeFt, 'the cloak exposes itself: ' + cloakedFt);
  });
}
console.log(failed === 0
  ? 'SJ RUNTIME GATE: ' + held + '/' + (held + failed) + ' laws hold'
  : 'SJ RUNTIME GATE FAILED: ' + failed + ' broken, ' + held + ' hold');
process.exit(failed === 0 ? 0 : 1);
