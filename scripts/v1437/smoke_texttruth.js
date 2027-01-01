#!/usr/bin/env node
// v1.4.37-beta29 smoke — the three text-truth legs of darkSmartJs
// (svgTextDark ride, canvas mono ride, clip-text ride) against a mock DOM.
const fs = require('fs');
const src = fs.readFileSync(
  'app/src/main/java/com/bolt/browser/media/MediaHook.java', 'utf8');
const m = /public static String darkSmartJs\(\)[^{]*\{([\s\S]*?)\n    \}/.exec(src);
let parts = [];
const re = /"((?:[^"\\]|\\.)*)"/g;
let mm;
while ((mm = re.exec(m[1])) !== null) parts.push(mm[1]);
let js = parts.join('');
js = js.replace(/\\"/g, '"').replace(/\\\\/g, '\\').replace(/\\n/g, '\n');
// harness: pull the functions under test + a tiny fake page walk
const ctx = { fails: [] };
function lumOf(c) {
  const p = /rgba?\(([\d.]+)[,\s]+([\d.]+)[,\s]+([\d.]+)/.exec(c || '');
  if (!p) return null;
  return (0.2126 * +p[1] + 0.7152 * +p[2] + 0.0722 * +p[3]) / 255;
}
global.getComputedStyle = (el) => el.__cs || {};
global.document = {
  createElement: () => ({ getContext: () => null, width: 0, height: 0 }),
  body: { querySelectorAll: () => [] },
};
global.window = {};
// turn the IIFE into a factory: run the defs, skip the walk driver
const factory = js.replace('}chunk();}catch(e){}})()',
  '};return {svgTextDark:svgTextDark,pixCanvas:pixCanvas,ridesFlip:ridesFlip,clipTextEl:clipTextEl,isMedia:isMedia,cnt:cnt};}catch(e){return {};}})();');
const H = eval(factory);
const cnt = H.cnt;

function svgEl(fill) {
  const node = { __cs: { fill, color: 'rgb(0,0,0)' }, textContent: 'Wordmark' };
  return { tagName: 'SVG', __cs: { fill: fill, color: 'rgb(0,0,0)' },
    querySelectorAll: () => [node], getBoundingClientRect: () => ({ width: 300, height: 80 }) };
}
function t(name, got, want) {
  const ok = JSON.stringify(got) === JSON.stringify(want);
  console.log((ok ? '  PASS ' : '  FAIL ') + name + ' -> ' + JSON.stringify(got));
  if (!ok) ctx.fails.push(name);
}
// svg wordmark: dark text nodes, large rect — the old m>64 veto killed it
const wm = svgEl('rgb(0,0,0)');
t('svgTextDark(dark wordmark)', H.svgTextDark(wm), true);
t('ridesFlip(dark wordmark, any size)', H.ridesFlip(wm), true);
t('census svt counted', cnt.svt >= 1, true);
// light-filled svg text keeps the counter
t('svgTextDark(light svg text)', H.svgTextDark(svgEl('rgb(255,255,255)')), false);
// colorful svg root: svgTextDark false (fill not gray-lum path), rides falls to size law
const col = svgEl('rgb(200,30,30)');
col.querySelectorAll = () => [{ __cs: { fill: 'rgb(0,0,0)' }, textContent: 'x' }];
t('ridesFlip(colorful large svg w/ dark text)', H.ridesFlip(col), true); // text law wins (it IS text)
const colNoText = { tagName: 'SVG', __cs: { fill: 'rgb(200,30,30)', color: 'rgb(0,0,0)' },
  querySelectorAll: () => [], getBoundingClientRect: () => ({ width: 300, height: 80 }) };
t('ridesFlip(colorful large svg no text)', H.ridesFlip(colNoText), false);
// canvas: monochrome -> rides; colorful -> content; blank -> unknown(keep)
function canvasOf(pixels) {
  const el = { tagName: 'CANVAS', __cs: {} };
  global.document.createElement = () => ({
    width: 24, height: 24,
    getContext: () => ({
      drawImage: () => {},
      getImageData: () => ({ data: pixels }),
    }),
  });
  return el;
}
const grayPx = [];
for (let i = 0; i < 24 * 24; i++) grayPx.push(20, 20, 20, 255);
t('ridesFlip(mono canvas chart)', H.ridesFlip(canvasOf(grayPx)), true);
t('census cvx counted', cnt.cvx >= 1, true);
const satPx = [];
for (let i = 0; i < 24 * 24; i++) satPx.push(220, 30, 30, 255);
t('ridesFlip(colorful canvas)', H.ridesFlip(canvasOf(satPx)), false);
const blank = [];
for (let i = 0; i < 24 * 24; i++) blank.push(0, 0, 0, 0);
t('ridesFlip(blank canvas keeps pixels)', H.ridesFlip(canvasOf(blank)), false);
// clip-text: the gradient wordmark rides instead of the NI counter
const clipped = { tagName: 'DIV', __cs: { webkitBackgroundClip: 'text', backgroundClip: 'text', backgroundImage: 'url(x)' } };
t('clipTextEl(background-clip:text)', H.clipTextEl(clipped), true);
const normal = { tagName: 'DIV', __cs: { webkitBackgroundClip: 'border-box', backgroundClip: 'border-box' } };
t('clipTextEl(normal div)', H.clipTextEl(normal), false);
// isMedia: a riding canvas is NOT media (it rides the page inversion)
t('isMedia(riding mono canvas)', H.isMedia(canvasOf(grayPx)), false);
t('isMedia(colorful canvas)', H.isMedia(canvasOf(satPx)), true);
console.log(ctx.fails.length ? 'SMOKE FAILED' : 'SMOKE GREEN');
process.exit(ctx.fails.length ? 1 : 0);
