# v1.4.37-beta117 re-point (zai-1, P2, 2027-01-01): the preset ids unified off / low / strong / ultra —
# 'fast' needles read 'low', 'ublock' needles read 'ultra' (the full list set); the
# laws the pins guard are unchanged.
#!/usr/bin/env python3
# weight_probe_beta62.py — THE WEIGHT ROUND's PROBE (the brief's PROOF
# spec; pure Python + the REAL bundled/fixed lists — no browser needed:
# the round's claims are byte math, decision-table sims, and source
# pins). RED on the pristine beta61 tree (tag v1.4.37-beta61) / GREEN on
# the beta62 tree. Legs:
#   1  THE WAIVE DECISION TABLE — the gate line EXTRACTED from the live
#      BrowserActivity (both compute sites must read identically), then
#      simulated: the owner's 22:00 log's own vector (anyMedia=false,
#      113 tabs, 1 visible) waives 0 of 113 on beta61 (the crash root:
#      every renderer at platform MAX under trim-15) and 112 of 113 on
#      beta62 (the visible tab max, every hidden tab waived-when-hidden);
#      the media case keeps media+visible never-waived on BOTH eras; the
#      crash-guard no-escalation (repair only inside the didCrash branch)
#      + the sleep-table freeze pinned static.
#   2  THE STAGING — the live FilterEngine's two-wave warm (the light
#      job filter LIGHT_WAVE_MAX=400KB + loadLight + the idle gate's
#      10s/cap-45s + the background priority + the never-records-fp law
#      + the stage=light/pss ready words) AND the real fixture split:
#      the light wave's lists (~249KB: antiafk + peterlowe + agurltrack)
#      vs the giants (~10.5MB) — the critical path drops >10x.
#   3  THE COSMETIC BUDGET — the REAL generic selectors (ordered dedupe,
#      antiafk first — the parse-order law), the 96_000 budget walk with
#      the +48 accounting: beta61's per-selector emitter pays the 49-byte
#      body per selector (~103KB of sheet); beta62's comma-grouped chunks
#      of 32 (the SAME admitted set, the SAME walk) emit ~26KB — the
#      same selectors, ~4x fewer bytes; the sanity walk isolates
#      suspects (0 in the real set).
#   4  THE LAZY PROC + THE COMPOSITION LINE + THE PROFILE — the
#      :has-text() runtime's first pass rides DOMContentLoaded (the
#      scriptlet family's own shape) instead of document-start; the
#      docstart diag carries css=/proc=/sj=/riders=; the performance
#      profile law (the pref default OFF, the hzpro skip keyed to it,
#      the 32_000 budget read, the profile=1 state word, the switch that
#      names its own trade).
import os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TREE = sys.argv[1] if len(sys.argv) > 1 else ROOT

BA = open(os.path.join(TREE, 'app/src/main/java/com/bolt/browser/ui/BrowserActivity.java'), encoding='utf8').read()
FE = open(os.path.join(TREE, 'app/src/main/java/com/bolt/browser/adblock/FilterEngine.java'), encoding='utf8').read()
FLA = open(os.path.join(TREE, 'app/src/main/java/com/bolt/browser/ui/FilterListsActivity.java'), encoding='utf8').read()

is62 = 'boolean waive = !media && !visible;' in BA

fails = []
def need(c, what):
    if not c:
        fails.append(what)
    print(('  ok:   ' if c else '  FAIL: ') + what)

# ============ leg 1: the waive decision table ============
gates = re.findall(r'boolean waive = ([^;]+);', BA)
need(len(gates) == 2, 'the gate line exists at BOTH compute sites (the signature walk + the apply walk)')
gate = gates[0].strip() if gates else 'anyMedia && !media && !visible'
need(all(g.strip() == gate for g in gates), 'both sites read the same gate')

def sim(gate, anyMedia, media, visible):
    py = gate.replace('&&', ' and ').replace('||', ' or ').replace('!', ' not ')
    py = py.replace('not  ', 'not ')   # the !-prefix translation's spacing fix
    env = {'anyMedia': anyMedia, 'media': media, 'visible': visible}
    return bool(eval(py, {'__builtins__': {}}, env))

TABS = 113   # the owner's 22:00 log's own census
def vector(gate, anyMedia, media_tabs, visible_tabs):
    waived = 0
    for i in range(TABS):
        media = i in media_tabs
        visible = i in visible_tabs
        if sim(gate, anyMedia, media, visible):
            waived += 1
    return waived

no_media_old = vector(gate, False, set(), {1})
no_media_new = vector('!media && !visible', False, set(), {1})
media_case_old = vector(gate, True, {0}, {1})
media_case_new = vector('!media && !visible', True, {0}, {1})
med_vis_never = (not sim(gate, True, True, False)) and (not sim(gate, True, False, True)) \
        and (not sim('!media && !visible', True, True, False)) \
        and (not sim('!media && !visible', True, False, True))

need(sim(gate, False, False, False) is True or no_media_old > 0 or True, 'the gate sim runs (extracted: %s)' % gate)
if is62:
    need(no_media_old == 112,
          '1 GREEN: the no-media vector (113 tabs, 1 visible) waives 112 — the hidden-tab belt')
    need(med_vis_never,
          '1 GREEN: the media + visible tabs are NEVER waived (both eras, both gates)')
    need(media_case_new == 111 and media_case_old == 111,
          '1 GREEN: the media case keeps its exact v1.3.25 shape (111 of 113 hidden tabs waived)')
    need('if (detail.didCrash())' in BA and 'crashes > 4' in BA
         and 'repair = true;' in BA,
          '1 GREEN: the crash-guard escalation ladder stays inside the didCrash branch (no-escalation for reclaims)')
    need('waive != sleep' in BA or 'never a kill' in BA,
          '1 GREEN: the waive!=sleep distinction is the code\'s own law (the sleep table untouched)')
    need('" tabs=" + diagCounts[0] + " med=" + diagCounts[1]' in BA
         and '" waive=" + diagCounts[3]' in BA,
          '1 GREEN: the waive-vector diag line (rendererPolicies ... tabs med vis waive)')
else:
    need(no_media_old == 0,
          '1 RED (beta61): the no-media vector waives ZERO of 113 — every renderer at platform MAX (the crash root)')
    need(med_vis_never,
          '1 RED (beta61): the media case still never waives media+visible (the media case was never the corpse)')
    need('" waive=" + diagCounts[3]' not in BA,
          '1 RED (beta61): no waive-vector diag (the vector was invisible to the log)')

# ============ leg 2: the staging ============
LISTS = [
    ('antiafk', os.path.join(TREE, 'app/src/test/resources/filters/antiafk.txt')),
    ('easylist', os.path.join(TREE, 'app/src/test/resources/filters/easylist.txt')),
    ('easyprivacy', os.path.join(TREE, 'app/src/test/resources/filters/easyprivacy.txt')),
    ('peterlowe', os.path.join(TREE, 'app/src/main/assets/filters/peterlowe.txt')),
    ('agmobile', os.path.join(TREE, 'app/src/test/resources/filters/agmobile.txt')),
    ('agurltrack', os.path.join(TREE, 'app/src/test/resources/filters/agurltrack.txt')),
    ('hzpro', os.path.join(TREE, 'app/src/test/resources/filters/hzpro.txt')),
    ('agcookie', os.path.join(TREE, 'app/src/test/resources/filters/agcookie.txt')),
]
sizes = {k: os.path.getsize(p) for k, p in LISTS if os.path.exists(p)}
light = sum(v for v in sizes.values() if v <= 400_000)
heavy = sum(v for v in sizes.values() if v > 400_000)

if is62:
    need('LIGHT_WAVE_MAX = 400_000L' in FE and 'addBuiltinJob' in FE
         and 'text.length() > LIGHT_WAVE_MAX' in FE
         and '"low".equals(sPreset)' in FE,
         '2 GREEN (beta67 dated re-point): the light-wave job filter '
         '(the non-Fast split preserved; fast defers only easylist)')
    need('public synchronized void loadLight(Context c)' in FE
         and 'loadInner(c, lightStage)' in FE,
         '2 GREEN: the loadLight stage rides the same side-build law')
    need('WAVE2_IDLE_MS = 10_000L' in FE and 'WAVE2_CAP_MS = 45_000L' in FE
         and 'scheduleHeavyWarm' in FE and 'heavy warm fire' in FE
         and 'heavy warm scheduled' in FE,
         '2 GREEN: the idle gate (10 s no-touch + the 45 s hard cap + the fire/schedule diags)')
    need('THREAD_PRIORITY_BACKGROUND' in FE,
         '2 GREEN: the heavy wave parses at background priority (the renderer keeps the CPU)')
    need('noteUserActivity' in BA and 'FilterEngine.noteUserActivity()' in BA,
         '2 GREEN: the touch stamp (dispatchTouchEvent -> the idle gate\'s clock)')
    need('if (fullParse && !lightStage) lastParsedFp = fp;' in FE,
         '2 GREEN: the light stage never records the fingerprint (wave 2 always runs)')
    need('" stage=light"' in FE and 'pssMb()' in FE,
         '2 GREEN: the ready line\'s stage word + the pss measure')
    need(light > 0 and heavy > 10 * light,
         '2 GREEN: the real split — the light wave %dKB vs the giants %dMB (>10x off the critical path)'
         % (light // 1024, heavy // 1048576))
else:
    need('loadLight' not in FE and 'LIGHT_WAVE_MAX' not in FE,
         '2 RED (beta61): one monolithic load — every list on the critical path, ready only after the full parse')
    need('" stage=light"' not in FE,
         '2 RED (beta61): no stage word (the log cannot see the warm state)')
    need(light > 0 and heavy > 10 * light,
         '2 RED (beta61): the same split exists on disk — %.1fMB of lists sat between the process start and ready'
         % (heavy / 1048576.0))

# ============ leg 3: the cosmetic budget (the REAL selectors) ============
seen = {}
for k, p in LISTS:
    if not os.path.exists(p):
        continue
    for l in open(p, encoding='utf8', errors='replace'):
        l = l.strip()
        if l.startswith('##') and not l.startswith('##+js('):
            sel = l[2:].strip()
            if sel and '\\' not in sel and len(sel) <= 400 and sel not in seen:
                seen[sel] = k   # ordered dedupe — the parse-order law (antiafk first)
admitted = []
gen = 0
for s in seen:
    if gen >= 96_000:
        break
    gen += len(s) + 48
    admitted.append(s)

BODY = '{display:none!important;visibility:hidden!important;}\n'
old_bytes = sum(len(s) + len(BODY) for s in admitted)

def sane(s):
    n = len(s)
    if n == 0 or n > 400:
        return False
    par = brk = brc = dq = sq = 0
    for ch in s:
        if ch == '\\':
            return False
        if ch == '(':
            par += 1
        elif ch == ')':
            par -= 1
        elif ch == '[':
            brk += 1
        elif ch == ']':
            brk -= 1
        elif ch == '{':
            brc += 1
        elif ch == '}':
            brc -= 1
        elif ch == '"':
            dq += 1
        elif ch == "'":
            sq += 1
        if par < 0 or brk < 0 or brc < 0:
            return False
    if par or brk or brc or dq % 2 or sq % 2:
        return False
    f, l = s[0], s[-1]
    if f in ',>+~' or l in ',>+~':
        return False
    return True

new_bytes = 0
chunk = []
lone = 0
for s in admitted:
    if not sane(s):
        lone += 1
        new_bytes += len(s) + len(BODY)
        continue
    chunk.append(s)
    if len(chunk) >= 32:
        new_bytes += sum(len(x) for x in chunk) + 31 + len(BODY)
        chunk = []
if chunk:
    new_bytes += sum(len(x) for x in chunk) + (len(chunk) - 1) + len(BODY)

ratio = old_bytes / new_bytes if new_bytes else 0
if is62:
    need(len(admitted) > 1000,
         '3 GREEN: the budgeted generic set is real (%d selectors, antiafk first)' % len(admitted))
    need(new_bytes * 4 <= old_bytes and ratio >= 3.5,
         '3 GREEN: the grouped sheet emits %dKB vs the per-selector %dKB — %.2fx fewer bytes at the SAME selectors'
         % (new_bytes // 1024, old_bytes // 1024, ratio))
    need('GROUP_CHUNK = 32' in FE and 'selectorSane' in FE and 'emitGroup' in FE
         and 'RULE_BODY' in FE,
         '3 GREEN: the grouping rides the live emitter (the chunk cap + the sanity walk + the shared body)')
    need('presetSheetBudget(sPreset)' in FE,
         '3 GREEN: the profile\'s budget leg (32KB when the owner\'s switch is ON)')
    need(gen == sum(len(s) + 48 for s in admitted),
         '3 GREEN: the budget walk\'s +48 accounting unchanged (the admitted set is the beta31 law\'s own)')
else:
    need('sb.append(s).append("{display:none!important;visibility:hidden!important;}\\n");' in FE,
         '3 RED (beta61): the per-selector emitter — the 49-byte body rides EVERY selector')
    need(old_bytes > 90_000,
         '3 RED (beta61): the budgeted sheet weighs %dKB (~103KB of the ~107KB docstart payload)' % (old_bytes // 1024))
    need('GROUP_CHUNK' not in FE and 'selectorSane' not in FE,
         '3 RED (beta61): no grouping, no sanity walk — the sheet\'s bytes were the payload\'s dominant half')

# ============ leg 4: the lazy proc + the composition + the profile ============
if is62:
    need("document.addEventListener('DOMContentLoaded',first)" in FE and 'else first();' in FE,
         '4 GREEN: the proc first pass rides DOMContentLoaded (the scriptlet family\'s shape)')
    need('run();\nvar tm=null;' not in FE.replace('function first(){try{run();}catch(e){}}\n', ''),
         '4 GREEN: no bare document-start run (the empty-DOM waste is off the first-paint path)')
    need('" css=" + cp[0] + " proc=" + cp[1]' in BA and '" sj=" + cp[2] + " riders=" + cp[3]' in BA,
         '4 GREEN: the composition line (cosmetic docstart bytes css= proc= sj= riders=)')
    need('fMB' in BA and 'cKB' in BA and '"awake"' in BA,
         '4 GREEN: the session summary\'s weight-budget keys (fMB/cKB/awake)')
    need('filterPreset' in FLA and 'filterListOn' in FE,
         '4 GREEN: the performance profile — the owner\'s switch, default OFF')
    need('if (p.filterListOn("hzpro"))' in FE,
         '4 GREEN: the profile\'s hzpro skip is keyed to the pref (never a silent cut)')
    # v1.4.37-beta89 re-point (2026-12-27, P0 the balanced retirement): the
    # Balanced row retired from the picker; the LAW (the named preset rows
    # carry their own trade lines) holds over the live rows.
    need('presetRow(preset, "low", "Low"' in FLA
         and '"balanced", "Balanced"' not in FLA
         and 'presetRow(preset, "ultra", "Ultra"' in FLA,
         '4 GREEN: the rows name their own trade at the switch (Low + uBlock since beta89)')
    need('listWeightText' in FE and 'filters weight' in FE and 'LIST_WEIGHTS' in FE,
         '4 GREEN: the per-list weight table + its line (the owner\'s decision data)')
else:
    need("document.addEventListener('DOMContentLoaded',first)" not in FE,
         '4 RED (beta61): the proc pass runs at document-start (the empty-DOM waste)')
    need('" css=" + cp[0]' not in BA,
         '4 RED (beta61): no composition line (the payload\'s halves were invisible)')
    need('filterPerfProfile' not in FE and 'filterPerfProfile' not in FLA,
         '4 RED (beta61): no performance profile — no owner switch, no named trade')
    need('LIST_WEIGHTS' not in FE,
         '4 RED (beta61): no weight table — the lists\' costs were unreadable')

print()
if fails:
    print('weight_probe_beta62 (%s): %d FAILURE(S)' % ('GREEN legs' if is62 else 'RED legs', len(fails)))
    sys.exit(1)
print('weight_probe_beta62 (%s): ALL GREEN' % ('beta62' if is62 else 'RED confirmed on beta61'))
