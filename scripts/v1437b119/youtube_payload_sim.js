// youtube_payload_sim.js — v1.4.37-beta119 (zai-A) — replay the REAL
// engine's Ultra decision set inside a real Chromium, the way the DEVICE
// delivers it.
//
// usage: NODE_PATH=<global node_modules> PLAYWRIGHT_BROWSERS_PATH=<cache> \
//        node youtube_payload_sim.js <outDir> <preset|baseline> <label> [urls]
//
// <outDir>/<preset>_payload_<host>.js  the EXACT document-start string the
//   device registers for that host (CosmeticDocStart.buildPayload over the
//   engine's cssFor / proceduralJs / scriptletJs for the host);
// <outDir>/<preset>_replay.tsv         the engine's verdict for every captured
//   real request of a YouTube session (the instrument's replay report).
//
// THE MOMENT: Android WebView runs addDocumentStartJavaScript scripts from
// RenderFrameImpl::RunScriptsAtDocumentElementAvailable — the document
// element exists, no page script has run. Playwright's addInitScript runs
// one moment earlier (no root yet — the payload's own style line would
// throw, which the DEVICE never sees). This harness therefore injects the
// payload as the FIRST inline script after the <html> start tag of the main
// document (route.fetch -> insert -> fulfill, CSP bypassed like a
// browser-initiated script), i.e. at the device's moment; a one-line probe
// script before it records that moment (root present, ytcfg not yet built).
// Network: exactly the URLs the engine blocked are aborted (the replay
// report) — the same decisions the tunnel makes on the device.
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

const [outDir, preset, label] = process.argv.slice(2);
const BASELINE = preset === 'baseline';
const WATCH = 'https://www.youtube.com/watch?v=dQw4w9WgXcQ';
const SEARCH = 'https://www.youtube.com/results?search_query=never+gonna+give+you+up';

function read(name) { try { return fs.readFileSync(path.join(outDir, name), 'utf8'); } catch (e) { return ''; } }
const blocked = new Set();
if (!BASELINE) {
  for (const line of read(preset + '_replay.tsv').split('\n').slice(1)) {
    const f = line.split('\t');
    if (f.length >= 6 && f[1] !== 'allow') blocked.add(f[5]);
  }
}
const payloads = BASELINE ? {} : {
  'www.youtube.com': read(preset + '_payload_www.youtube.com.js'),
  'm.youtube.com': read(preset + '_payload_m.youtube.com.js'),
  'youtube.com': read(preset + '_payload_youtube.com.js'),
};
if (!BASELINE && !payloads['www.youtube.com']) { console.error('no payload for www.youtube.com in ' + outDir); process.exit(2); }
const PROBE = '<script>window.__boltMoment={root:!!document.documentElement,head:!!document.head,ytcfg:typeof window.ytcfg,t:Math.round(performance.now())};</script>';

async function playerState(page) {
  return page.evaluate(() => {
    const v = document.querySelector('video');
    return { video: !!v, readyState: v ? v.readyState : null, duration: v && isFinite(v.duration) ? +v.duration.toFixed(1) : null,
      time: v ? +v.currentTime.toFixed(2) : null, paused: v ? v.paused : null, err: v && v.error ? v.error.code : null,
      player: !!document.querySelector('#movie_player'), playability: (window.ytInitialPlayerResponse && window.ytInitialPlayerResponse.playabilityStatus) ? window.ytInitialPlayerResponse.playabilityStatus.status : null };
  });
}

(async () => {
  const browser = await chromium.launch({ headless: true, args: ['--autoplay-policy=no-user-gesture-required', '--mute-audio'] });
  const ctx = await browser.newContext({ viewport: { width: 412, height: 915 }, locale: 'en-US', bypassCSP: true });
  const page = await ctx.newPage();
  let aborted = 0, injected = 0;
  await ctx.route('**/*', async route => {
    const req = route.request();
    const url = req.url();
    if (!BASELINE && blocked.has(url)) { aborted++; return route.abort(); }
    try {
      if (req.isNavigationRequest() && req.frame() === page.mainFrame() && req.resourceType() === 'document') {
        const p = BASELINE ? '' : payloads[new URL(url).hostname];
        if (p) {
          const resp = await route.fetch();
          let body = await resp.text();
          if (/<html[^>]*>/i.test(body)) {
            body = body.replace(/<html[^>]*>/i, m => m + PROBE + '<script>' + p + '</script>');
            injected++;
            const headers = { ...resp.headers() };
            delete headers['content-encoding']; delete headers['content-length'];
            return route.fulfill({ response: resp, body, headers });
          }
        }
      }
    } catch (e) { /* fall through to the network */ }
    return route.continue();
  });
  const pageErrors = [];
  page.on('pageerror', e => pageErrors.push(String(e && e.message || e).slice(0, 160)));
  const res = { label, when: new Date().toISOString(), pages: {} };
  const t0 = Date.now();
  await page.goto('https://www.youtube.com/', { waitUntil: 'domcontentloaded', timeout: 60000 });
  await page.waitForTimeout(7000);
  res.pages.home = await page.evaluate(() => ({ title: document.title.slice(0, 60), items: document.querySelectorAll('ytd-rich-item-renderer').length,
    moment: window.__boltMoment || null, armed: !!window.__boltCosmeticArmed, sj: !!window.__boltSj,
    styleBytes: (document.getElementById('bolt-adcss') || {}).textContent ? document.getElementById('bolt-adcss').textContent.length : 0,
    ytcfgSet: typeof (window.ytcfg || {}).set,
    text: document.body.innerText.replace(/\n+/g, ' | ').slice(0, 160) }));
  res.pages.home.ms = Date.now() - t0;
  await page.goto(SEARCH, { waitUntil: 'domcontentloaded', timeout: 60000 });
  await page.waitForTimeout(7000);
  res.pages.search = await page.evaluate(() => ({ title: document.title.slice(0, 60), results: document.querySelectorAll('ytd-video-renderer').length,
    moment: window.__boltMoment || null, armed: !!window.__boltCosmeticArmed, sj: !!window.__boltSj }));
  const tw = Date.now();
  await page.goto(WATCH, { waitUntil: 'domcontentloaded', timeout: 60000 });
  await page.waitForTimeout(9000);
  res.pages.watch = await playerState(page);
  res.pages.watch.moment = await page.evaluate(() => window.__boltMoment || null);
  res.pages.watch.armed = await page.evaluate(() => !!window.__boltCosmeticArmed);
  res.pages.watch.ms = Date.now() - tw;
  res.pages.playCall = await page.evaluate(() => { const v = document.querySelector('video'); if (!v) return 'no-video'; return v.play().then(() => 'play-ok').catch(e => 'play-err:' + e.name); });
  await page.waitForTimeout(8000);
  const after = await playerState(page);
  res.pages.watchAfterTap = after;
  res.pages.played = after.time !== null && after.time > 1 && after.paused === false;
  await page.evaluate(() => { window.scrollTo(0, 1600); });
  await page.waitForTimeout(6000);
  res.pages.comments = await page.evaluate(() => ({ threads: document.querySelectorAll('ytd-comment-thread-renderer, ytd-comment-renderer').length }));
  res.injected = injected;
  res.aborted = aborted;
  res.pageErrors = pageErrors.slice(0, 8);
  await browser.close();
  console.log(JSON.stringify(res, null, 1));
})().catch(e => { console.error('SIM FAILED', e && e.message); process.exit(1); });
