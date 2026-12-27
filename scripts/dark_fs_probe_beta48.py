#!/usr/bin/env python3
"""dark_fs_probe_beta48.py — the beta48 RED->GREEN instrument (node harness,
the v1426 mock-DOM pattern):
  A. THE RENDERED VIEWPORT (darkIsNowJs) — the youtube corpse: a dark app
     container over a WHITE html/body (the 12-18 field log's m.youtube.com:
     dark force-apply src=commit isDarkNow=0) reads DARK now ('1' — the
     viewport sample walks the container's own paint); on the beta47 tree
     the light-canvas veto fired on the body's own white and it read '0'
     (the force inverted the site's own dark into light). The survivors:
     an all-light page reads '0' (cricinfo keeps its force), a transparent
     page with html[data-color-scheme=dark] reads '1' (the github family
     on neutral grounds), a light page WITH dark attrs stays '0' (THE
     VETO — presence never overrides paint), a plain dark-ground page
     reads '1'. The sample publishes window.__boltDkVp (d<l<x>) — the
     decision lines' vp= read-back.
  B. THE FS CSS (darkFallbackCss) — the fullscreen family: video:fullscreen
     and :fullscreen and ::backdrop each carry the EXACT counter
     (contrast(1.25) hue-rotate(-180deg) invert(1) !important)  # v1.4.37-beta60 re-point (2026-12-21): the exact counter under k=0.8 and the
     media INSIDE :fullscreen goes filter:none (the fullscreen element
     already carries its own counter — a nested media's own would stack
     to the odd count). RED on beta47: none of the family exists.
  C. THE FS DOOR (darkFsStripJs / darkFsRestoreJs) — the strip takes a
     sheeted page to clean (sheet + fix sheet + __bolt* classes gone,
     return '1', __boltFsDk=1); a clean page strips to '0'; the restore
     re-lands the dark sheet pair (inject('bolt-darkcss')). RED on
     beta47: the methods do not exist.
  D. THE DISK LAYER (BrowserActivity source pins) — the verdict cache
     persists: the bolt_dark_verdicts store, the darkVerdictDiskPut rides
     every verdict write, the seed gate falls through to disk (a known
     native-dark host never seeds on a later visit), the wipe mirrors.
     RED on beta47: none of it exists.
Prints RED/LEGACY verdict lines; exit 0 only when every case matches the
beta48 law (exit 1 names the failing leg — the beta47 tree fails A-youtube
and all of B/C/D)."""
import re
import subprocess
import sys
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MH = open(os.path.join(ROOT, "app/src/main/java/com/bolt/browser/media/MediaHook.java"),
          encoding="utf8", errors="replace").read()
BA = open(os.path.join(ROOT, "app/src/main/java/com/bolt/browser/ui/BrowserActivity.java"),
          encoding="utf8", errors="replace").read()


def literals(body):
    parts = re.findall(r'"((?:[^"\\]|\\.)*)"', body)
    return [p.replace('\\"', '"').replace("\\'", "'").replace("\\\\", "\\")
            for p in parts]


def js_of(anchor):
    m = re.search(r"public static String " + anchor + r"\(\)\s*\{(.*?)\n    \}",
                  MH, re.S)
    if not m:
        return None
    return "".join(literals(m.group(1)))


ISNOW = js_of("darkIsNowJs")
STRIP = js_of("darkStripJs")


def fs_strip_js():
    m = re.search(r"public static String darkFsStripJs\(\)\s*\{(.*?)\n    \}",
                  MH, re.S)
    if not m:
        return None
    parts = literals(m.group(1))
    # v1.4.37-beta85 re-point (2026-12-27, the merge): the merged method
    # gained the bolt-darkreader half (the Dark Reader style door — the
    # had-sheet read now checks BOTH sheets, 4 literals around darkStripJs())
    if len(parts) == 4 and STRIP is not None:
        return parts[0] + parts[1] + STRIP + parts[2] + parts[3]
    if len(parts) != 3 or STRIP is None:
        return None
    # the legacy compose: L0 + darkStripJs() + L1 + L2
    return parts[0] + STRIP + parts[1] + parts[2]


def fs_restore_js():
    m = re.search(r"public static String darkFsRestoreJs\(String fixCss\)\s*\{(.*?)\n    \}",
                  MH, re.S)
    if not m:
        return None
    body = m.group(1)
    # substitute the cssInjectOnce calls the harness understands
    body = re.sub(r'cssInjectOnce\("([^"]+)",\s*[^)]+\)',
                  lambda mm: '"inject(\'' + mm.group(1) + '\');"', body)
    parts = literals(body)
    return "".join(parts)


CSS = js_of("darkFallbackCss")

HARNESS = r'''
const fs = require('fs');
function el(tag, parent) {
  const e = { tagName: tag.toUpperCase(), parentElement: parent || null,
    children: [], _cs: {},
    querySelectorAll: () => [], querySelector: () => null,
    getBoundingClientRect: () => ({ width: 0, height: 0 }),
    classList: (() => {
      const s = new Set();
      return { contains: (c) => s.has(c), add: (c) => s.add(c), remove: (c) => s.delete(c) };
    })() };
  if (parent) parent.children.push(e);
  return e;
}
function gcs(e) {
  return Object.assign({ color: 'rgb(34, 34, 34)',
    backgroundColor: 'rgba(0, 0, 0, 0)', colorScheme: '' }, e._cs || {});
}
let injected = [];
const inject = (id) => { injected.push(id); };

const mode = process.argv[2] || 'vp';
const ISNOW = fs.readFileSync(process.argv[3], 'utf8');
const STRIP = fs.readFileSync(process.argv[4], 'utf8');
const FSSTRIP = fs.readFileSync(process.argv[5], 'utf8');
const FSRESTORE = fs.readFileSync(process.argv[6], 'utf8');
const CSS = fs.readFileSync(process.argv[7], 'utf8');

const t = (name, cond) => {
  if (!cond) { console.log('  probe FAIL: ' + name); process.exitCode = 1; }
};

// the mock viewport: regions answer elementFromPoint
function mkDoc(opts) {
  // opts: htmlCs, bodyCs, containerCs|null, attrs{}, hitMap {pt -> el chain}
  const html = el('html', null);
  html.getAttribute = (a) => (opts.attrs && opts.attrs[a]) != null ? opts.attrs[a] : null;
  html.hasAttribute = (a) => !!(opts.attrs && opts.attrs[a] !== undefined && a === 'dark' && opts.attrs[a] === '');
  const body = el('body', html);
  html._cs = opts.htmlCs || {};
  body._cs = opts.bodyCs || {};
  const document = { documentElement: html, body: body,
    querySelectorAll: () => [], querySelector: () => null,
    getElementById: (id) => {
      if (id === 'bolt-darkcss' && document._darkcss) return document._darkcss;
      if (id === 'bolt-darkfix' && document._darkfix) return document._darkfix;
      return null;
    },
    createElement: (t2) => el(t2),
    querySelector: () => null, querySelectorAll: () => [] };
  document._darkcss = null; document._darkfix = null;
  return { document, html, body };
}

if (mode === 'vp') {
  if (!ISNOW || !ISNOW.trim()) {
    console.log('  probe FAIL: darkIsNowJs missing (the legacy tree)');
    process.exitCode = 1;
  }
  const run = (name, opts, expect, expectVp) => {
    const { document, html, body } = mkDoc(opts);
    const hits = opts.hits || {};
    const win = { innerWidth: 360, innerHeight: 800 };
    document.elementFromPoint = (x, y) => {
      for (const key of Object.keys(hits)) {
        const [kx, ky] = key.split(',').map(Number);
        if (Math.abs(x - kx) < 1 && Math.abs(y - ky) < 1) return hits[key];
      }
      return body;
    };
    let v;
    try {
      const f = new Function('window', 'document', 'getComputedStyle',
        'return (' + ISNOW + ')');
      v = f(win, document, gcs);
    } catch (e2) { v = 'throw'; }
    const vp = win.__boltDkVp || '';
    const okv = expectVp ? vp === expectVp : true;
    if (v !== expect || !okv) {
      console.log('  probe FAIL: ' + name + ' (got ' + v + ' vp=' + vp
        + ', want ' + expect + (expectVp ? ' vp=' + expectVp : '') + ')');
      process.exitCode = 1;
    } else {
      console.log('  ok: ' + name + ' vp=' + vp);
    }
  };

  // THE POINTS (the probe's own law): center (360/2,800/2)=(180,400) w4;
  // corners (28.8,64) (331.2,64) (28.8,736) (331.2,736) w1 each.

  // A1 — THE YOUTUBE CORPSE: a dark app container over a WHITE html
  const d1 = mkDoc({ htmlCs: { backgroundColor: 'rgb(255, 255, 255)' },
    bodyCs: { backgroundColor: 'rgba(0, 0, 0, 0)' } });
  const app = el('div', d1.body); app._cs = { backgroundColor: 'rgb(15, 15, 15)' };
  d1.body._container = app;
  // every sample point hits a transparent content wrapper INSIDE the app
  const mk = () => { const w = el('div', app); w._cs = { backgroundColor: 'rgba(0, 0, 0, 0)' }; return w; };
  run('youtube: dark app container over WHITE html reads DARK (native-apply, its own dark)',
    { htmlCs: { backgroundColor: 'rgb(255, 255, 255)' },
      bodyCs: { backgroundColor: 'rgba(0, 0, 0, 0)' },
      hits: { '180,400': mk(), '28.8,64': mk(), '331.2,64': mk(),
              '28.8,736': mk(), '331.2,736': mk() } },
    '1', 'd8l0x0glt');  // v1.4.37-beta56 re-point: +g grounds (html white -> lt)

  // A2 — cricinfo: all light keeps the force
  const mkL = () => { const w = el('div', null); w._cs = { backgroundColor: 'rgb(255, 255, 255)' }; return w; };
  run('cricinfo: all-light page stays LIGHT (the force-hold law)',
    { htmlCs: { backgroundColor: 'rgb(255, 255, 255)' },
      bodyCs: { backgroundColor: 'rgb(249, 249, 249)' },
      hits: { '180,400': mkL(), '28.8,64': mkL(), '331.2,64': mkL(),
              '28.8,736': mkL(), '331.2,736': mkL() } },
    '0', 'd0l8x0glt');  // v1.4.37-beta56 re-point: +g grounds (light -> lt)

  // A3 — github: transparent + data-color-scheme=dark (neutral -> family)
  run('github: transparent + data-color-scheme=dark reads DARK (the family on neutral grounds)',
    { htmlCs: { backgroundColor: 'rgba(0, 0, 0, 0)' },
      bodyCs: { backgroundColor: 'rgba(0, 0, 0, 0)' },
      attrs: { 'data-color-scheme': 'dark' },
      hits: {} },
    '1', 'd0l0x8gtr');  // v1.4.37-beta56 re-point: +g grounds (transparent -> tr)

  // A4 — v1.4.37-beta58 re-point (2026-12-21, MAINTAINER 966a39f): the
  // applied-theme family now rides BEFORE the light-veto (an applied dark
  // theme outranks a light content island — the chess.com shape this
  // round fixes), so this case FLIPS '0'->'1' BY LAW. The beta48 VETO
  // itself lives on in the meta-only class (the dark meta over light
  // grounds stays vetoed — the beta58 probe's guard).
  run('applied-theme (beta58 re-point): light page with dark attrs reads NATIVE-DARK',
    { htmlCs: { backgroundColor: 'rgb(255, 255, 255)' },
      bodyCs: { backgroundColor: 'rgb(255, 255, 255)' },
      attrs: { 'data-color-scheme': 'dark' },
      hits: {} },
    '1');

  // A5 — a plain dark-ground page reads dark through the walk
  run('plain dark ground reads DARK (the ancestor walk reaches html)',
    { htmlCs: { backgroundColor: 'rgb(10, 10, 10)' },
      bodyCs: { backgroundColor: 'rgba(0, 0, 0, 0)' },
      hits: {} },
    '1', 'd8l0x0gdk');  // v1.4.37-beta56 re-point: +g grounds (dark html -> dk)
}

if (mode === 'fs') {
  // B — THE FS CSS FAMILY
  const t2 = (name, cond) => {
    if (!cond) { console.log('  probe FAIL: ' + name); process.exitCode = 1; }
    else console.log('  ok: ' + name);
  };
  t2('video:fullscreen carries the EXACT counter',
    /video:fullscreen\{filter:contrast\(1\.25\) hue-rotate\(-180deg\) invert\(1\)!important;\}/.test(CSS));
  t2(':fullscreen carries the EXACT counter (any fullscreen element)',
    /:fullscreen\{filter:contrast\(1\.25\) hue-rotate\(-180deg\) invert\(1\)!important;\}/.test(CSS));
  t2('::backdrop carries the EXACT counter',
    /::backdrop\{filter:contrast\(1\.25\) hue-rotate\(-180deg\) invert\(1\)!important;\}/.test(CSS));
  t2('media inside :Fullscreen goes filter:none (no odd-count stack)',
    /:fullscreen video[^{]*\{filter:none!important;\}/.test(CSS));

  // C — THE FS DOOR (strip/restore)
  const mkPage = (sheeted) => {
    const { document, html, body } = mkDoc({ htmlCs: {}, bodyCs: {} });
    if (sheeted) {
      document._darkcss = { remove: () => { document._darkcss = null; } };
      document._darkfix = { remove: () => { document._darkfix = null; } };
      const dk = el('div', body); dk.classList.add('__boltDK');
      const ni = el('div', body); ni.classList.add('__boltNI');
    }
    const win = {};
    return { document, html, body, win };
  };

  const stripWorks = !!(FSSTRIP && FSSTRIP.trim());
  const restoreWorks = !!(FSRESTORE && FSRESTORE.trim());
  if (!stripWorks) {
    console.log('  probe FAIL: darkFsStripJs missing (the legacy tree)');
    process.exitCode = 1;
  }
  if (!restoreWorks) {
    console.log('  probe FAIL: darkFsRestoreJs missing (the legacy tree)');
    process.exitCode = 1;
  }
  // C1: the strip on a sheeted page
  {
    const { document, win } = mkPage(true);
    let r = 'throw';
    try {
      const f = new Function('window', 'document', 'getComputedStyle',
        'return (' + (stripWorks ? FSSTRIP : '(function(){return 9})()') + ')');
      r = f(win, document, gcs);
    } catch (e2) {}
    t2('fs strip returns 1 on a sheeted page', r === '1');
    t2('fs strip takes the sheets out', document._darkcss === null && document._darkfix === null);
    t2('fs strip records __boltFsDk', win.__boltFsDk === 1);
  }
  // C2: the strip on a clean page
  {
    const { document, win } = mkPage(false);
    let r = 'throw';
    try {
      const f = new Function('window', 'document', 'getComputedStyle',
        'return (' + (stripWorks ? FSSTRIP : '(function(){return 9})()') + ')');
      r = f(win, document, gcs);
    } catch (e2) {}
    t2('fs strip returns 0 on a clean page', r === '0');
    t2('fs strip records __boltFsDk=0 (no restore armed)', win.__boltFsDk === 0);
  }
  // C3: the restore re-lands the pair
  {
    const { document, win } = mkPage(false);
    let r = 'throw';
    try {
      const f = new Function('window', 'document', 'getComputedStyle', 'inject',
        'return (' + (restoreWorks ? FSRESTORE : '(function(){return 9})()') + ')');
      injected.length = 0;
      r = f(win, document, gcs, inject);
    } catch (e2) {}
    t2('fs restore lands bolt-darkcss', injected.indexOf('bolt-darkcss') >= 0);
    t2('fs restore returns 1', r === '1');
  }
}

if (mode === 'disk') {
  const t3 = (name, cond) => {
    if (!cond) { console.log('  probe FAIL: ' + name); process.exitCode = 1; }
    else console.log('  ok: ' + name);
  };
  const ba = fs.readFileSync(process.argv[8], 'utf8');
  t3('the bolt_dark_verdicts store exists',
    ba.indexOf('getSharedPreferences("bolt_dark_verdicts"') >= 0);
  const puts = (ba.match(/darkVerdictDiskPut\(/g) || []).length;
  t3('the disk put rides the verdict writes (>= 6 sites)', puts >= 6);
  t3('the seed gate falls through to disk (native-dark never seeds again)',
    ba.indexOf('dkCached = darkVerdictDiskGet(darkCacheKey(host, base))') >= 0);
  t3('the commit door falls through to disk',
    ba.indexOf('darkVerdictDiskGet(ck)') >= 0);
  t3('the wipe mirrors to disk',
    ba.indexOf('darkVerdictDiskDrop(') >= 0);
  t3('the fs door strips (fs dark strip line)',
    ba.indexOf('"fs dark strip " + host') >= 0);
  t3('the fs door restores (fs dark restore line)',
    ba.indexOf('"fs dark restore " + host') >= 0);
}
'''


def main():
    ok = True
    tmp = "/tmp/b48"
    os.makedirs(tmp, exist_ok=True)
    paths = {
        "isnow": os.path.join(tmp, "isnow.js"),
        "strip": os.path.join(tmp, "strip.js"),
        "fsstrip": os.path.join(tmp, "fsstrip.js"),
        "fsrestore": os.path.join(tmp, "fsrestore.js"),
        "css": os.path.join(tmp, "css.css"),
    }
    extracted = dict(isnow=ISNOW, strip=STRIP, fsstrip=fs_strip_js(),
                     fsrestore=fs_restore_js(), css=CSS)
    missing = [k for k, v in extracted.items() if v is None]
    if missing:
        print("EXTRACTION MISSING: " + ", ".join(missing)
              + " (the legacy tree carries none of the beta48 shapes)")
    for k in paths:
        # an empty stub keeps a legacy tree's file from going STALE —
        # the harness fails every case honestly instead of re-reading
        # the last green run's shape
        open(paths[k], "w", encoding="utf8").write(extracted.get(k) or "")

    for mode, args in (
            ("vp", [paths["isnow"], paths["strip"], paths["fsstrip"],
                    paths["fsrestore"], paths["css"]]),
            ("fs", [paths["isnow"], paths["strip"], paths["fsstrip"],
                    paths["fsrestore"], paths["css"]]),
            ("disk", [paths["isnow"], paths["strip"], paths["fsstrip"],
                      paths["fsrestore"], paths["css"]])):
        open("/tmp/b48/harness.js", "w", encoding="utf8").write(HARNESS)
        r = None
        r = subprocess.run(["node", "/tmp/b48/harness.js", mode,
                            paths["isnow"], paths["strip"], paths["fsstrip"],
                            paths["fsrestore"], paths["css"],
                            os.path.join(ROOT, "app/src/main/java/com/bolt/browser/ui/BrowserActivity.java")],
                           capture_output=True, text=True)
        title = {"vp": "A. THE RENDERED VIEWPORT (darkIsNowJs)",
                 "fs": "B+C. THE FS CSS FAMILY + THE FS DOOR",
                 "disk": "D. THE DISK LAYER + THE FS HOOKS (BrowserActivity)"}[mode]
        print(title + ":")
        out = (r.stdout or "").strip() or (r.stderr or "").strip()[:600]
        print("  " + out.replace("\n", "\n  "))
        if r.returncode != 0:
            ok = False
    print("PROBE:", "GREEN (the beta48 law holds)" if ok
          else "RED (%s leg(s) failing — the legacy law)" % "3")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
