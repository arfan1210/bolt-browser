#!/usr/bin/env python3
# v1.4.37-beta60 — THE GREY-FLOOR + FORCE-PIN PROBE (the brain's beta60
# brief, MAINTAINER 5cff0f8; the owner's 12-21 16:43 beta59 log: the NEW
# white-border regression around many elements; the forced-dark surfaces
# still show no grey depth; the Play Store still does not stick).
#
# THE THREE LAWS THIS PROBE PROVES:
#   A. THE BUILT-IN FORCE-DARK PIN — play.google.com is pinned: always
#      invert, never strip, never seed-native (the seed rides every
#      document, the commit door reads its verdict as LIGHT, the light
#      branch skips the observer + the watch probes, the settle
#      force-forces unconditionally, every strip leg is guarded).
#   B. THE DOOR SIMULATION — the pinned store site ends SHEET-ON
#      whatever its unstable theme paints (the strip-then-light corpse
#      dead) while chess.com + the still-light guard + the non-pinned
#      juggle laws ride byte-identically (the frozen beta59 set).
#   C. THE WHITE-RING MODEL + THE GREY FLOOR — the beta59 blanket
#      rgba(255,255,255,0.24) lightened dark-pre-invert edges into the
#      post-invert LIGHT ring (the aggressive white border); the none
#      rule has NO ring at all; the grey floor k=0.8 (white -> #1A,
#      #F5 -> #22, #E8 -> #2C) with the EXACT counter 1.25
#      (0.8 x 1.25 = 1.0000).
#
# RED on the pristine beta59 tree (the blanket shadow + the k=0.9 floor
# + the un-pinned store), GREEN here. Run: python3
# scripts/dark_depth_probe_beta60.py [tree-root]
import json
import math
import os
import re
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TREE = sys.argv[1] if len(sys.argv) > 1 else ROOT
MH = os.path.join(TREE, 'app/src/main/java/com/bolt/browser/media/MediaHook.java')
BA = os.path.join(TREE, 'app/src/main/java/com/bolt/browser/ui/BrowserActivity.java')
MH_TEXT = open(MH, encoding='utf8', errors='replace').read()
BA_TEXT = open(BA, encoding='utf8', errors='replace').read()

fails = []


def need(cond, what):
    print(("  ok:   " if cond else "  FAIL: ") + what)
    if not cond:
        fails.append(what)


def js_of(method):
    m = re.search(r"public static String " + method + r"\([^)]*\)\s*\{(.*?)\n    \}",
                  MH_TEXT, re.S)
    if not m:
        return None
    body = re.sub(r"(?m)^[ \t]*//.*$\n?", "", m.group(1))
    parts = re.findall(r'"((?:[^"\\]|\\.)*)"', body)
    return "".join(p for p in parts).replace('\\"', '"').replace("\\\\", "\\").replace("\\n", "\n")


EMIT_CSS = js_of("darkFallbackCss") or ''

# ---- A. THE PIN POLICY detected from the live Java ----
print('A. THE BUILT-IN FORCE-DARK PIN (detected from the live Java)')
need('private boolean darkPinnedForce(String host)' in BA_TEXT
     and 'play.google.com".equals(' in BA_TEXT,
     'the policy helper lives (exact-host play.google.com)')
need('final boolean lpin = darkPinnedForce(lhost);' in BA_TEXT,
     'the light branch reads the pin at its arm')
need('"dark force-pin "' in BA_TEXT
     and '(built-in — no watch)' in BA_TEXT,
     "the pin's no-watch arm carries the 'dark force-pin' line")
need('" (pinned) isDarkNow="' in BA_TEXT
     and 'darkReadHyst(lck, paintDark);' in BA_TEXT
     and 'dark force-pin-hold "' in BA_TEXT,
     "the pinned settle force-forces unconditionally (the '(pinned)' line + the read rides the ledger)")
need('cached.booleanValue() && darkPinnedForce(host)' in BA_TEXT,
     'the commit-door cached read is pinned LIGHT (the settle-strip/heal legs unreachable)')
need('if (nativeDark && darkPinnedForce(sHost))' in BA_TEXT,
     'the SPA re-decide honors the pin (no spa-native strip)')
need('if (nativeDark && darkPinnedForce(host))' in BA_TEXT,
     'the no-cache commit probe honors the pin (force whatever the paint)')
need('if (nowDark && darkPinnedForce(host))' in BA_TEXT,
     'the manual doors (toggle/sweep) honor the pin (force-apply, no native-apply)')
need('if (darkPinnedForce(rhost)) return;' in BA_TEXT,
     'the watch probe carries the belt-and-braces pin guard')
need('|| darkPinnedForce(host)) {' in BA_TEXT
     and '? "force-pin"' in BA_TEXT,
     'the seed gate seeds EVERY pinned document (reason=force-pin)')

# the frozen beta59 laws still live for every NON-pinned host
# v1.4.37-beta67 re-point (2026-12-23): the stable-host light arm rides
# the DEDUP (the observer kept; the settle survives in the capability arm)
light_i = BA_TEXT.find('THE LIGHT DEDUP')
need(light_i > 0, 'the beta67 light-branch law documents (the dedup)')
lseg = BA_TEXT[light_i - 200:light_i + 14000] if light_i > 0 else ''
need('"dark watch-arm "' in BA_TEXT
     and 'darkThemeWatchProbe(lw, lhost, lck, 300);' in BA_TEXT
     and 'darkThemeWatchProbe(lw, lhost, lck, 800);' in BA_TEXT
     and 'darkThemeWatchProbe(lw, lhost, lck, 1500);' in BA_TEXT,
     'the non-pin light branch still arms the observer + the 300/800/1500 probes')
need('"dark settle-strip "' in BA_TEXT and '"dark settle-force "' in BA_TEXT
     and '"dark settle-armed "' in BA_TEXT,
     'the non-pin settle keeps its strip/force legs (the beta59 shape)')
need(BA_TEXT.count('dark flip-hold "') == 1
     and BA_TEXT.count('dark dedup-hold "') == 2,
     'the flip-hysteresis legs (beta67 re-point: the capability heal + the dedup-hold pair for the stable hosts)')
need('private final java.util.HashMap<String, Boolean> darkLastRead' in BA_TEXT
     and 'private boolean darkReadHyst(String ck, boolean now)' in BA_TEXT,
     'the hysteresis ledger + the record/agree door live')
need('private final java.util.HashSet<String> darkPinLogged' in BA_TEXT,
     "the pin's own dedupe ledger rides beside the verdict cache")

# ---- B. THE FAKE-CLOCK DOOR SIMULATION ----
print('B. THE DOOR SIMULATION (fake clock, the REAL darkIsNowJs verdict, the PIN leg)')
SIM = r'''
const fs = require('fs');
global.setInterval = () => 0;
const ISNOW = fs.readFileSync(process.argv[2], 'utf8');
const POLICY = JSON.parse(fs.readFileSync(process.argv[3], 'utf8'));
const SITES = JSON.parse(fs.readFileSync(process.argv[4], 'utf8'));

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
function verdictFor(state) {
  const html = el('html', null);
  html.getAttribute = (a) => (state.attrs && state.attrs[a]) != null ? state.attrs[a] : null;
  html.hasAttribute = () => false;
  if (state.htmlClass) html.className = state.htmlClass;
  const body = el('body', html);
  html._cs = { backgroundColor: state.htmlBg };
  body._cs = { backgroundColor: state.bodyBg };
  const document = { documentElement: html, body: body,
    querySelectorAll: () => [], querySelector: () => null };
  const win = { innerWidth: 360, innerHeight: 800 };
  document.elementFromPoint = () => {
    const w = el('div', null); w._cs = { backgroundColor: state.hitBg }; return w;
  };
  const f = new Function('window', 'document', 'getComputedStyle', 'return (' + ISNOW + ')');
  try { return f(win, document, gcs); } catch (e) { return '0'; }
}
function record(ledger, ck, v) {
  const prev = ledger[ck]; ledger[ck] = v;
  return prev !== undefined && prev === v;
}

for (const site of SITES) {
  const PIN = POLICY.pinPlay && site.pinned;
  const out = { name: site.name, inverted: null, decisions: [],
                doubleStart: null, doubleEnd: null };
  const ledger = {};
  const cache = { v: site.verdict0 };
  let sheetNow = false;
  for (const doc of site.docs) {
    const paint = (t) => {
      let st = doc.states[doc.initial];
      for (const [tt, name] of (doc.breakpoints || [])) if (t >= tt) st = doc.states[name];
      return st;
    };
    const timers = [];
    if (doc.branch === 'light') {
      if (PIN) {
        // v1.4.37-beta60 — THE PINNED LIGHT BRANCH: the seed rides
        // (the sheet lands at doc-start), the watch never arms, the
        // settle force-forces unconditionally.
        sheetNow = true;
        timers.push({ at: 500, kind: 'settle' });
      } else if (POLICY.lightSettle) {
        sheetNow = true;                    // the SEEDED sheet stays
        timers.push({ at: 300, kind: 'watch' });
        timers.push({ at: 800, kind: 'watch' });
        timers.push({ at: 1500, kind: 'watch' });
        timers.push({ at: 500, kind: 'settle' });
      } else if (POLICY.lightImmediate) {
        sheetNow = true; out.decisions.push('force@0');    // the beta58 corpse
        timers.push({ at: 2500, kind: 'late' });
      }
    } else {
      timers.push({ at: 500, kind: 'settle' });            // the native settle
    }
    for (let t = 0; t <= 3600; t += 50) {
      for (const tm of timers) {
        if (tm.at === t && !tm.done) {
          tm.done = true;
          const v = verdictFor(paint(t));
          if (tm.kind === 'watch') {
            if (v === '1') { sheetNow = false; cache.v = true; record(ledger, 'k', true);
              out.decisions.push('strip@' + t); }
            else { record(ledger, 'k', false); }
          } else if (tm.kind === 'settle') {
            if (PIN) {
              // THE PIN'S SETTLE: always invert, never strip — the paint
              // read (dark = the store's own flicker UNDER the seeded
              // sheet) rides the diag, the decision is the policy.
              record(ledger, 'k', v === '1');
              sheetNow = true; cache.v = false;
              out.decisions.push('force@' + t);
              timers.push({ at: t + 2500, kind: 'late' });
            } else if (v === '1') {
              sheetNow = false; cache.v = true; record(ledger, 'k', true);
              out.decisions.push('strip@' + t);
              timers.push({ at: t + 2500, kind: 'heal' });
            } else if (doc.branch === 'light') {
              // the light branch: the INITIAL apply agrees with the cached
              // LIGHT verdict - ungated (the brief's own law)
              record(ledger, 'k', false); sheetNow = true;
              out.decisions.push('force@' + t);
              timers.push({ at: t + 2500, kind: 'late' });
            } else {
              // the native-dark settle-force: the HYSTERESIS flip
              const agree = record(ledger, 'k', false);
              if (POLICY.hysteresis && !agree) {
                out.decisions.push('flip-hold@' + t);
              } else {
                sheetNow = true; cache.v = false;
                out.decisions.push('force@' + t);
                timers.push({ at: t + 2500, kind: 'late' });
              }
            }
          } else if (tm.kind === 'heal') {
            if (v === '0') {
              const agree = record(ledger, 'k', false);
              if (POLICY.hysteresis && !agree) {
                out.decisions.push('flip-hold@' + t);       // THE JUGGLE KILL
              } else {
                sheetNow = true; cache.v = false;
                out.decisions.push('cache-heal@' + t);      // the beta58 juggle
              }
            } else { record(ledger, 'k', true); }
          } else if (tm.kind === 'late') {
            if (v === '1') {
              if (PIN) {
                // THE PIN'S LATE LEG: the store's own dark landing
                // mid-load never strips — the sheet HOLDS.
                out.decisions.push('pin-hold@' + t);
              } else {
                sheetNow = false; cache.v = true;
                out.decisions.push('late-flip@' + t);
              }
            }
            else { out.decisions.push('hold@' + t); }
          }
        }
      }
      // the double-invert window: the sheet sits over a DARK paint
      const dark = verdictFor(paint(t)) === '1';
      if (sheetNow && dark) {
        if (out.doubleStart === null) out.doubleStart = t;
        out.doubleEnd = t;
      }
    }
  }
  out.inverted = sheetNow;
  console.log(JSON.stringify(out));
}
'''.strip()

L = dict(htmlBg='rgb(255, 255, 255)', bodyBg='rgb(249, 249, 249)',
         hitBg='rgb(255, 255, 255)')
D = dict(htmlBg='rgb(38, 36, 25)', bodyBg='rgb(43, 40, 33)',
         hitBg='rgb(240, 233, 219)',
         attrs={'data-theme': 'dark'})   # the applied theme (the family fires)
SITES = [
    # 1. chess.com REGRESSION (the frozen beta59 law): the theme lands
    # before the settle -> the settle strips. The pin must not touch it.
    dict(name='chess (theme@400) REGRESSION: the settle strips (the beta59 law)',
         verdict0=False,
         docs=[dict(branch='light', initial='L', states=dict(L=L, D=D),
                    breakpoints=[[400, 'D']])],
         wantInverted=False, wantDoubleBound=150, wantDecisions=['strip@500']),
    # 2. the still-light guard REGRESSION (cricinfo/TDS class): the
    # genuinely-light site forces at the settle — unchanged by the pin.
    dict(name='still-light site REGRESSION: forces at the settle',
         verdict0=False,
         docs=[dict(branch='light', initial='L', states=dict(L=L, D=L),
                    breakpoints=[])],
         wantInverted=True, wantDouble=False, wantDecisionPrefix='force@'),
    # 3. THE PINNED PLAY STORE (the round's own site): the store paints
    # its own dark flicker at the settle (initial D) and settles LIGHT
    # at 2500. THE PIN: the seeded sheet + the unconditional settle
    # force + the late hold -> the page ends SHEET-ON whatever the
    # store painted (the not-sticking corpse dead). THE NAMED TRADE:
    # the store's own dark flicker UNDER the seeded sheet reads as a
    # double-invert window bounded by the store's own settle (0->2450
    # here — the brief's own call: consistency over the transient). On
    # beta59 (no pin): the settle reads dark -> strip@500 -> the heal
    # reads light -> flip-hold -> the sheet is OFF over a LIGHT page.
    dict(name='playstore PINNED: the store ends SHEET-ON whatever its theme '
              'paints (force@500 + the late hold; never a strip)',
         pinned=True, verdict0=False,
         docs=[dict(branch='light', initial='D', states=dict(L=L, D=D),
                    breakpoints=[[2500, 'L']])],
         wantInverted=True, wantDoubleBound=2500, wantDecisions=['force@500'],
         wantNoDecision='strip'),
    # 4. the non-pinned unstable host REGRESSION (the beta59 juggle-kill
    # law): settle reads dark -> strip; the heal's lone light read
    # flip-HOLDS — the hysteresis still rides for every other host.
    dict(name='unstable host (settle dark, heal light) REGRESSION: the heal '
              'flip-HOLDS (the beta59 juggle kill)',
         verdict0=True,
         docs=[dict(branch='native', initial='D', states=dict(D=D, L=L),
                    breakpoints=[[2500, 'L']])],
         wantInverted=False, wantDouble=False,
         wantDecisions=['strip@500', 'flip-hold@3000'], wantNoDecision='cache-heal'),
]

# the policy read live from the Java (the pin legs + the beta59 shapes)
PIN_PLAY = ('private boolean darkPinnedForce(String host)' in BA_TEXT
            and 'final boolean lpin = darkPinnedForce(lhost);' in BA_TEXT
            and '" (pinned) isDarkNow="' in BA_TEXT
            and 'if (darkPinnedForce(rhost)) return;' in BA_TEXT)
LIGHT_SETTLE = '"dark watch-arm "' in BA_TEXT and 'darkThemeWatchProbe(lw, lhost, lck, 300)' in BA_TEXT
HYST = 'darkReadHyst' in BA_TEXT and 'dark flip-hold ' in BA_TEXT

ISNOW = js_of("darkIsNowJs")
if ISNOW:
    with tempfile.TemporaryDirectory() as td:
        isnow_path = os.path.join(td, 'isnow.js')
        open(isnow_path, 'w', encoding='utf8').write(ISNOW)
        pol_path = os.path.join(td, 'policy.json')
        open(pol_path, 'w', encoding='utf8').write(json.dumps(
            dict(pinPlay=PIN_PLAY, lightSettle=LIGHT_SETTLE, hysteresis=HYST)))
        sites_path = os.path.join(td, 'sites.json')
        open(sites_path, 'w', encoding='utf8').write(json.dumps(SITES))
        sim_path = os.path.join(td, 'sim.js')
        open(sim_path, 'w', encoding='utf8').write(SIM)
        r = subprocess.run(['node', sim_path, isnow_path, pol_path, sites_path],
                            capture_output=True, text=True, cwd=td)
        results = [json.loads(x) for x in r.stdout.strip().split('\n') if x.strip()]
        for site, res in zip(SITES, results):
            decs = res['decisions']
            ok = res['inverted'] == site['wantInverted']
            for wd in site.get('wantDecisions', []):
                if wd not in decs:
                    ok = False
            if site.get('wantNoDecision') and any(
                    d.startswith(site['wantNoDecision']) for d in decs):
                ok = False
            if site.get('wantDouble') is False and res['doubleStart'] is not None:
                ok = False
            if 'wantDoubleBound' in site:
                span = (res['doubleEnd'] - res['doubleStart']
                        if res['doubleStart'] is not None else 99999)
                if span > site['wantDoubleBound']:
                    ok = False
            need(ok, site['name'] +
                 ' — inverted=' + str(res['inverted']) +
                 ' decisions=[' + ','.join(decs) + ']' +
                 (' DOUBLE-INVERT ' + str(res['doubleStart']) + '->' +
                  str(res['doubleEnd']) if res['doubleStart'] is not None else ''))
        if r.returncode != 0 or not results:
            print('   stderr: ' + r.stderr[:400])
            need(False, 'the sim harness itself ran clean')
else:
    need(False, 'darkIsNowJs extracted from the live tree')

# ---- C. THE WHITE-RING MODEL (the beta59 blanket vs the none rule) ----
print('C. THE WHITE-RING MODEL (the blanket shadow vs the none rule)')


def clamp8(v):
    v = int(round(v))
    return 0 if v < 0 else (255 if v > 255 else v)


def f_of(c, k):
    """F = invert(1) hue-rotate(180deg) contrast(k) on an rgb triple."""
    z = [255.0 - x for x in c]
    t = math.radians(180)
    ct, st = math.cos(t), math.sin(t)
    m = [[0.213 + ct * 0.787 - st * 0.213, 0.715 - ct * 0.715 - st * 0.715,
          0.072 - ct * 0.072 + st * 0.928],
         [0.213 - ct * 0.213 + st * 0.143, 0.715 + ct * 0.285 + st * 0.140,
          0.072 - ct * 0.072 - st * 0.283],
         [0.213 - ct * 0.213 - st * 0.787, 0.715 - ct * 0.715 + st * 0.715,
          0.072 + ct * 0.928 + st * 0.072]]
    z = [sum(m[i][j] * z[j] for j in range(3)) for i in range(3)]
    z = [k * (x - 127.5) + 127.5 for x in z]
    return tuple(clamp8(v) for v in z)


def hexf(c, k):
    return '#%02X%02X%02X' % f_of(c, k)


# the live tree's k (read from the emitted root rule) and the shadow rule
k_m = re.search(r'html\{filter:invert\(1\) hue-rotate\(180deg\) contrast\(([\d.]+)\)',
                EMIT_CSS)
K = float(k_m.group(1)) if k_m else 0.0
NONE_RULE = '{box-shadow:none!important;}' in EMIT_CSS
BLANKET = 'rgba(255,255,255,0.24)' in EMIT_CSS
need(NONE_RULE and not BLANKET,
     'the emitted sheet carries box-shadow:none on the family (the blanket retired)')
# the ring math, honestly named for both rounds:
# the beta59 blanket over a dark-pre-invert element edge (#202124 — a
# Google dark-button class) blended with the white 0.24-alpha shadow:
EDGE = (0.24 * 255 + 0.76 * 32, 0.24 * 255 + 0.76 * 33, 0.24 * 255 + 0.76 * 36)
ring59 = f_of(EDGE, 0.9)                    # the beta59 k
ground59 = f_of((255, 255, 255), 0.9)
delta59 = ring59[0] - ground59[0]
need(delta59 >= 0x50,
     'the beta59 ring model: the blended edge strip post-invert sits >=0x50 '
     'above the ground (the aggressive light ring — the corpse the eye saw) '
     '[delta=%d]' % delta59)
# the beta60 shape: NO shadow -> the element's own dark bg inverts to the
# light chip; the chip contrasts the dark ground (the correct read) with
# no blended ring at all
chip60 = f_of((32, 33, 36), K)
ground60 = f_of((255, 255, 255), K)
need(chip60[0] - ground60[0] >= 0x50,
     'the none-rule shape: the dark-bg element still reads as a LIGHT chip on '
     'the dark ground (the visibility the eye needs) [delta=%d]'
     % (chip60[0] - ground60[0]))
need('rgba(255,255,255,0.24)' not in EMIT_CSS,
     'no white-alpha shadow literal anywhere in the emitted sheet')

# ---- D. THE GREY-FLOOR MODEL (the ladder + the exact composition) ----
print('D. THE GREY-FLOOR MODEL (k=0.8, the exact counter 1.25)')


def ladder(h):
    return '#%02X%02X%02X' % f_of(tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)), K)


need(abs(K - 0.8) < 0.0001,
     'the live root filter pins k=0.8 (read from the emitted sheet: %s)' % K)
need(ladder('#FFFFFF') in ('#191919', '#1A1A1A'),
     'white -> #1A dark-GREY (the floor the eye READS as grey — the k=0.9 '
     'floor #0D read as black) [got %s]' % ladder('#FFFFFF'))


def ladder_close(h, target, tol=1):
    got = f_of(tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)), K)
    return all(abs(g - t) <= tol for g, t in zip(got, target))


need(ladder_close('#000000', (230, 230, 230)),
     'black -> #E6 light-grey (the text side; the +/-1 channel hair is the '
     'hue-matrix float noise) [got %s]' % ladder('#000000'))
need(ladder('#F5F5F5') in ('#212121', '#222222'),
     '#F5 -> #22 (the brief\'s #21 is the int-truncation hair; round() lands '
     '#22) [got %s]' % ladder('#F5F5F5'))
need(ladder('#E8E8E8') in ('#2B2B2B', '#2C2C2C'),
     '#E8 -> #2C (the elevation ladder step) [got %s]' % ladder('#E8E8E8'))
need(K * (1.0 / K) == 1.0 and abs(0.8 * 1.25 - 1.0) < 1e-12,
     'the composition is EXACT: 0.8 x 1.25 = 1.0000 (no rounding class this round)')
need(EMIT_CSS.count('contrast(1.25) hue-rotate(-180deg) invert(1)') >= 5,
     'the F^-1 counters ride contrast(1.25) in the EMITTED sheet (the media '
     'family + DK + IF + the fullscreen trio; the exact inverse 1/k = 1.25)')
need(MH_TEXT.count('invert(1) hue-rotate(180deg) contrast(0.8)!important;') >= 3,
     'the F restores (the MC family + the fix directives) ride the new F')
need("var CFLIP='contrast(1.25) hue-rotate(-180deg) invert(1)';" in MH_TEXT,
     'the CFLIP own-counter signature matches the new F^-1 (the walk guard)')
need('contrast(0.9)' not in EMIT_CSS + (js_of('darkSmartJs') or '')
     and 'contrast(1.1111)' not in EMIT_CSS + (js_of('darkSmartJs') or ''),
     'the old 0.9/1.1111 pair is fully retired from the EMITTED sheets')

# ---- E. THE FROZEN GUARDS (the shadow-adjacent lanes + the methods) ----
print('E. THE FROZEN GUARDS (the TC exemption, the autofill lanes, the methods)')
need('.__boltTC *:not(#__):not(#__){box-shadow:none!important;}' in MH_TEXT,
     'the TC clone exemption stays (a blanket never rides an unfiltered clone)')
need('-webkit-box-shadow:0 0 0 1000px #ffffff' in MH_TEXT
     and '-webkit-box-shadow:0 0 0 1000px #303134' in MH_TEXT,
     'the autofill inset fills ride untouched (the higher-specificity pair — '
     'a different property lane than the retired blanket)')
need('public static String darkPreseedJs(String fixCss)' in MH_TEXT
     and 'public static String darkTcSampleJs()' in MH_TEXT
     and 'public static String darkIsNowJs()' in MH_TEXT
     and 'public static String darkWatchJs()' in MH_TEXT,
     'the preseed/TC-reader/verdict/watch methods untouched (the frozen set)')
WATCH = js_of("darkWatchJs")
need(WATCH is not None and 'new MutationObserver' in WATCH
     and 'attributeFilter' in WATCH and "'data-theme'" in WATCH,
     'the theme-watch observer byte-untouched (the pin skips ARMING it — '
     'the observer itself never changes)')

print()
if fails:
    print('FAILURES (%d):' % len(fails))
    for f in fails:
        print('  - ' + f)
    sys.exit(1)
print('dark_depth_probe_beta60: ALL GREEN (' + TREE + ')')
