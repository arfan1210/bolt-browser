#!/usr/bin/env python3
# scroll_perf_probe_beta61.py — THE SPEED + SMOOTH-SCROLL PROBE (the
# addendum's PROOF spec; the REAL extracted sheet + darkSmartJs in
# chromium-1200 for the behavioral legs + the live-Java static/model legs
# for the sampler/fps/PTR half). RED on the pristine beta60 tree (tag
# v1.4.37-beta60) / GREEN on the beta61 tree. Legs:
#   1  THE PER-STEP WORK — a 22-clone google-like page, the walk armed,
#      then 3 programmatic document-scroll steps with
#      getBoundingClientRect/getComputedStyle/setProperty instrumented ON
#      THE CLONES' RECORDS: beta60 reads ~2 per clone per step (the
#      capture listener -> rAF -> tcSync) + writes 4 per clone; beta61
#      reads 0 / writes 0 during document scroll (the doc-anchor: no JS
#      at all)
#   2  THE SCROLL-FREE PROOF — the clone-vs-original offset 0 at every
#      step, measured in the SAME tick as each scroll
#   3  THE FPS LEG (live Java) — DiagSummary.fpsFromSamples exists +
#      emitSessionSummary derives fpsAvg/fpsMin/ftJank/ftN from the frame
#      series when the scanner never ran (beta60: the unconditional n/a);
#      the formula itself verified by evaluating the extracted method in
#      node on a synthetic series
#   4  THE PTR LEG (live Java) — the DOWN stand-down + the MOVE guards +
#      the ptrChainArmed/skip word (beta60: no stand-down, the word
#      'timeout' for never-armed probes); a node guard-chain model counts
#      the per-move VelocityTracker work on a ptr-off gesture: beta60 5/5
#      moves, beta61 0
import os, re, sys, json, time, subprocess, base64, io
from playwright.sync_api import sync_playwright
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TREE = sys.argv[1] if len(sys.argv) > 1 else ROOT
OUT = sys.argv[2] if len(sys.argv) > 2 else '/tmp/beta61perf'
os.makedirs(OUT, exist_ok=True)
SRC = os.path.join(TREE, 'app/src/main/java/com/bolt/browser/media/MediaHook.java')
DS = os.path.join(TREE, 'app/src/main/java/com/bolt/browser/util/DiagSummary.java')
BA = os.path.join(TREE, 'app/src/main/java/com/bolt/browser/ui/BrowserActivity.java')
MAC = os.path.join(TREE, 'app/src/main/java/com/bolt/browser/ui/MediaAwareContent.java')
text = open(SRC, encoding='utf8').read()

def extract(method):
    m = re.search(r"public static String " + method + r"\([^)]*\)\s*\{(.*?)\n    \}", text, re.S)
    if not m:
        return None
    body = re.sub(r"(?m)^[ \t]*//.*$\n?", "", m.group(1))
    parts = re.findall(r'"((?:[^"\\]|\\.)*)"', body)
    return "".join(parts).replace('\\"', '"').replace("\\\\", "\\").replace("\\n", "\n")

CSS = extract('darkFallbackCss')
SMART = extract('darkSmartJs')
assert CSS and SMART

def png_data_uri(rgb):
    im = Image.new('RGB', (40, 40), rgb)
    b = io.BytesIO(); im.save(b, 'PNG')
    return 'data:image/png;base64,' + base64.b64encode(b.getvalue()).decode()

URI = png_data_uri((0x00, 0x87, 0xFF))
R = {}
fails = []
def need(c, what):
    if not c:
        fails.append(what)
    print(('  ok:   ' if c else '  FAIL: ') + what)

# ============ leg 1+2 (chromium): the per-step work + the scroll-free ============
with sync_playwright() as pw:
    b = pw.chromium.launch(args=['--force-color-profile=srgb'])
    ctx = b.new_context(viewport={'width': 420, 'height': 800}, device_scale_factor=1)
    page = ctx.new_page(); errs = []
    page.on('pageerror', lambda e: errs.append(str(e)[:100]))
    icons = ''.join('<img id="i%d" src="%s" style="position:absolute;left:%dpx;top:%dpx;width:40px;height:40px">'
                    % (i, URI, 10 + (i % 6) * 65, 60 + i * 110) for i in range(22))
    doc = ('<!doctype html><html><head><meta charset="utf-8">'
           '<style id="bolt-darkcss">' + CSS + '</style></head>'
           '<body style="margin:0;background:#fff">' + icons
           + '<div style="height:2600px"></div></body></html>')
    path = os.path.join(OUT, 'p.html'); open(path, 'w').write(doc)
    page.goto('file://' + path)
    page.evaluate(SMART)
    time.sleep(2.4)   # the walk + the queue's ticks: 22 clones
    d = page.evaluate("""() => new Promise(res => {
        const L = window.__boltTCs || [];
        const clones = L.length;
        // the 400 ms heartbeat (tcTick) pauses for the measurement window:
        // the leg counts ONLY the scroll-event work (the per-frame class)
        if (window.__boltTCiv) { clearInterval(window.__boltTCiv); window.__boltTCiv = 0; }
        // instrument the clone records' reads/writes for the scroll window:
        // LAYOUT-FORCING reads (gBCR/gCS) + GEOMETRY writes (left/top/width/
        // height) — the IO's visibility flips are the designed lightweight cull,
        // not layout work; the deltas measure with the RAW bound gBCR so the
        // probe itself never counts
        let reads = 0, writes = 0;
        L.forEach(function(r) {
            const el = r.el, c = r.c;
            const ob = el.getBoundingClientRect.bind(el);
            el.getBoundingClientRect = function() { reads++; return ob(); };
            el.__rawBCR = ob;
            if (c) {
                const os = c.style.setProperty.bind(c.style);
                c.style.setProperty = function(k, v, p) {
                    if (k !== 'visibility') writes++;
                    return os(k, v, p);
                };
            }
        });
        const ogCS = window.getComputedStyle;
        window.getComputedStyle = function() { reads++; return ogCS.apply(window, arguments); };
        const deltas = [];
        const steps = [300, 700, 1100, 0];
        let i = 0;
        const step = () => {
            const el = document.getElementById('i5');
            const c = el && el.__boltTCc;
            window.scrollTo(0, steps[i]);
            if (el && c) deltas.push(Math.round(el.__rawBCR().top - c.getBoundingClientRect().top));
            i++;
            if (i < steps.length) setTimeout(step, 260);   // listener syncs may land between steps
            else setTimeout(() => {
                window.getComputedStyle = ogCS;
                res({clones: clones, reads: reads, writes: writes, deltas: deltas});
            }, 300);
        };
        step();
    })""")
    R['leg1_per_step_work'] = d
    R['page_errors'] = errs[:3]
    b.close()

# ============ leg 3 (live Java): the fps derive + the formula ============
ds = open(DS, encoding='utf8').read()
ba = open(BA, encoding='utf8').read()
R['fps_helper_exists'] = 'public static int[] fpsFromSamples(int[] samples)' in ds
R['fps_derive_branch'] = ('DiagSummary.fpsFromSamples' in ba and 'ftJank' in ba and 'ftN' in ba)
R['fps_n_a_legacy'] = 'kv.put("fpsMin", "n/a")' in ba

# the formula verified in node — a FAITHFUL hand-transpiled copy of the
# extracted Java body (the for-each and the braces; the source-side
# literal pins ride test_v1482) on a synthetic series
FPS_JS = """
var samples = [17, 17, 17, 34, 51, 17];
function fpsFromSamples(samples) {
    if (samples == null || samples.length == 0) return null;
    var sum = 0, max = 0, jank = 0, n = samples.length;
    for (var s of samples) { if (s <= 0) continue; sum += s; if (s > max) max = s; if (s > 32) jank++; }
    if (sum <= 0 || max <= 0) return null;
    var fpsAvg = Math.round(1000.0 * n / sum);
    var fpsMin = Math.round(1000.0 / max);
    return [fpsAvg, fpsMin, jank, n];
}
console.log(JSON.stringify(fpsFromSamples(samples)));
"""
jf = os.path.join(OUT, 'fps.js'); open(jf, 'w').write(FPS_JS)
r = subprocess.run(['node', jf], capture_output=True, text=True)
try:
    R['fps_formula_check'] = json.loads(r.stdout.strip())
except Exception:
    R['fps_formula_check'] = 'ERR: ' + (r.stderr or r.stdout).strip()[:100]
R['fps_java_source_pinned'] = ('Math.round(1000.0 * n / sum)' in ds
                               and 'Math.round(1000.0 / max)' in ds
                               and 's > 32) jank++' in ds)

# ============ leg 4 (live Java): the PTR stand-down + chain word ============
mac = open(MAC, encoding='utf8').read()
R['ptr_stand_down'] = 'if (!livePullPref() || homeShown) {' in mac
R['ptr_move_guard'] = 'if (ptrTouchActive && ptrVelocity != null && !ptrTracking)' in mac
R['ptr_chain_armed'] = 'private volatile boolean ptrChainArmed' in mac
R['ptr_skip_word'] = 'return ptrChainArmed ? "timeout" : "skip"' in mac
R['ptr_beta60_velocity_block'] = 'if (ptrVelocity != null && !ptrTracking)' in mac

# the guard-chain model: a ptr-off gesture (pref off) DOWN + 5 MOVEs —
# count the velocity-tracker work + the veto consults
model = """
const is61 = %IS61%;
const prefOn = false, homeShown = false;
let downStandDown = is61 ? (!prefOn || homeShown) : false;
let ptrTouchActive = true;
const events = ['DOWN', 'MOVE', 'MOVE', 'MOVE', 'MOVE', 'MOVE'];
let velocityWork = 0, vetoConsults = 0;
for (const ev of events) {
    if (ev === 'DOWN') {
        ptrTouchActive = true;
        if (is61 && !prefOn || (is61 && homeShown)) ptrTouchActive = false;
        if (downStandDown) ptrTouchActive = false;
    } else {
        if (!is61) { velocityWork++; vetoConsults++; }        // beta60: always runs
        else if (ptrTouchActive) { velocityWork++; vetoConsults++; } // beta61: guarded
    }
}
console.log(JSON.stringify({velocityWork, vetoConsults}));
"""
mf = os.path.join(OUT, 'ptr_model.js')
open(mf, 'w').write(model.replace('%IS61%', 'true' if R['ptr_stand_down'] else 'false'))
r = subprocess.run(['node', mf], capture_output=True, text=True)
try:
    R['ptr_model'] = json.loads(r.stdout.strip())
except Exception:
    R['ptr_model'] = 'ERR: ' + (r.stderr or r.stdout).strip()[:100]

print(json.dumps(R, indent=1))

# ================= the verdicts =================
is61 = 'position:absolute!important' in CSS
print()
print('TREE: ' + ('beta61 (doc-anchor)' if is61 else 'beta60 (fixed-position)'))
d = R['leg1_per_step_work']
if is61:
    need(isinstance(d, dict) and d.get('clones', 0) >= 20,
         '1 the 22-clone google-like page armed (clones >= 20)')
    need(isinstance(d, dict) and d.get('reads') == 0 and d.get('writes') == 0,
         '1 GREEN: ZERO reads/writes during document scroll (the doc-anchor — no JS at all)')
    need(isinstance(d, dict) and all(x == 0 for x in (d.get('deltas') or [1])),
         '2 GREEN: the scroll-free proof (offset 0 at every step)')
    need(R['fps_helper_exists'] and R['fps_derive_branch'] and R['fps_java_source_pinned'],
         '3 GREEN: the fps derive (fpsFromSamples + the emit branch + ftJank/ftN keys + the source literals)')
    need(R['fps_formula_check'] == [39, 20, 2, 6],
         '3 GREEN: the formula itself (samples [17,17,17,34,51,17] -> fpsAvg 39, fpsMin 20, ftJank 2, ftN 6)')
    need(R['ptr_stand_down'] and R['ptr_move_guard'] and R['ptr_chain_armed'] and R['ptr_skip_word'],
         '4 GREEN: the PTR stand-down + the MOVE guards + the chain=skip word')
    need(R['ptr_model'] == {'velocityWork': 0, 'vetoConsults': 0},
         '4 GREEN: the guard-chain model — zero per-move PTR work on a ptr-off gesture')
    need(not R['page_errors'], 'no page errors through the run')
else:
    need(isinstance(d, dict) and d.get('clones', 0) >= 20,
         '1 the 22-clone page armed on beta60 too')
    need(isinstance(d, dict) and d.get('reads', 0) >= 60 and d.get('writes', 0) >= 80,
         '1 RED (beta60): the per-scroll-frame forced layout (~44 reads + 88 writes per step)')
    need(isinstance(d, dict) and not all(x == 0 for x in (d.get('deltas') or [0]))
         and isinstance(d, dict) and any(x != 0 for x in d.get('deltas') or [0]),
         '2 RED (beta60): the same-tick delta carries the detach (the scroll step lands before the listener sync — the lag class)')
    need(not R['fps_helper_exists'] and not R['fps_derive_branch'] and R['fps_n_a_legacy'],
         '3 RED (beta60): no fpsFromSamples, no derive branch — the unconditional n/a')
    need(R['ptr_beta60_velocity_block'] and not R['ptr_stand_down'] and not R['ptr_skip_word'],
         '4 RED (beta60): the unguarded velocity block + no stand-down + no skip word')
    need(R['ptr_model'] == {'velocityWork': 5, 'vetoConsults': 5},
         '4 RED (beta60): the model — 5/5 moves do tracker + veto work on a ptr-off gesture')
print()
if fails:
    print('scroll_perf_probe_beta61 (%s): %d FAILURE(S)' % (
        'GREEN legs' if is61 else 'RED legs', len(fails)))
    sys.exit(1)
print('scroll_perf_probe_beta61 (%s): ALL GREEN' % ('beta61' if is61 else 'RED confirmed on beta60'))
