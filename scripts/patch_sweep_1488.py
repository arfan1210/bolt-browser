#!/usr/bin/env python3
# patch_sweep_1488.py — appends the 5 missing dated re-point pairs to
# repin_gates_1488.py (the light-wave filter literal in 3 files + the
# per-key builtinList pin + preset_probe_beta63's fast-no-stage pin).
p = 'scripts/repin_gates_1488.py'
s = open(p, encoding='utf8').read()

anchor = "    ]\n    for old, new in pairs:"
assert anchor in s, "anchor not found"

Q = '"' * 3   # the triple-quote delimiter, spelled to avoid nesting hell

pair6a_old = (
    'need("LIGHT_WAVE_MAX = 400_000L" in FE\n'
    '     and "lightStage && (text == null || text.length() > LIGHT_WAVE_MAX)" in FE,\n'
    '     "the light-wave job filter: a giant never rides wave 1")'
)
pair6a_new = (
    'need("LIGHT_WAVE_MAX = 400_000L" in FE\n'
    '     and "text.length() > LIGHT_WAVE_MAX" in FE\n'
    '     and \'"fast".equals(sPreset)\' in FE,\n'
    '     "the light-wave job filter (beta67 dated re-point): the non-Fast "\n'
    '     "LIGHT_WAVE_MAX split preserved; the fast branch defers ONLY "\n'
    '     "easylist to the firstPaint wave")'
)
pair6b_old = (
    'need("LIGHT_WAVE_MAX = 400_000L" in FE\n'
    '     and "lightStage && (text == null || text.length() > LIGHT_WAVE_MAX)" in FE,\n'
    '     "the two-wave warm\'s light-wave job filter untouched (non-Fast)")'
)
pair6b_new = (
    'need("LIGHT_WAVE_MAX = 400_000L" in FE\n'
    '     and "text.length() > LIGHT_WAVE_MAX" in FE\n'
    '     and \'"fast".equals(sPreset)\' in FE,\n'
    '     "the two-wave warm\'s light-wave job filter (beta67 dated "\n'
    '     "re-point): the non-Fast split preserved; fast\'s own rule "\n'
    '     "defers only easylist")'
)
pair6c_old = (
    "    need('LIGHT_WAVE_MAX = 400_000L' in FE and 'addBuiltinJob' in FE\n"
    "         and 'lightStage && (text == null || text.length() > LIGHT_WAVE_MAX)' in FE,\n"
    "         '2 GREEN: the light-wave job filter (a giant never rides wave 1)')"
)
pair6c_new = (
    "    need('LIGHT_WAVE_MAX = 400_000L' in FE and 'addBuiltinJob' in FE\n"
    "         and 'text.length() > LIGHT_WAVE_MAX' in FE\n"
    "         and '\"fast\".equals(sPreset)' in FE,\n"
    "         '2 GREEN (beta67 dated re-point): the light-wave job filter '\n"
    "         '(the non-Fast split preserved; fast defers only easylist)')"
)
pair7_old = (
    'need("addBuiltinJob(jobs, lightStage, builtinList(c, p, \\"antiafk\\"), \\"Anti-adblock killer\\");" in FE,\n'
    '     "the pinned per-key builtinList shapes survive (the beta33 ladder\'s law)")'
)
pair7_new = (
    'need("addBuiltinJob(jobs, lightStage, \\"antiafk\\", builtinList(c, p, \\"antiafk\\"), \\"Anti-adblock killer\\");" in FE,\n'
    '     "the pinned per-key builtinList shapes survive (the beta33 "\n'
    '     "ladder\'s law; beta67 dated re-point: the call gained the key "\n'
    '     "param for the fast-light-core rule)")'
)
pair8_old = (
    "    need('\"fast\".equals(preset(app))' in FE and '!fast && !lightWarmStarted' in FE,\n"
    "         '2 GREEN: fast runs NO heavy wave (warmAsync never stages — the load IS complete)')"
)
pair8_new = (
    "    need('!lightWarmStarted && !heavyWarmPending' in FE\n"
    "         and '\"easylist\".equals(key)) return;' in FE,\n"
    "         '2 GREEN (beta67 dated re-point): fast stages the LIGHT core '\n"
    "         '(easylist alone defers — the firstPaint wave carries it)')"
)

def pair(old, new):
    o = Q + old + Q
    n = Q + new + Q
    return '        (' + o + ',\n         ' + n + '),'

extra_pairs = (
    '        # 6. THE LIGHT-WAVE FILTER literal (test_v1483 + test_v1484 +\n'
    '        #    weight_probe_beta62 pin the beta62 one-literal shape; the\n'
    '        #    beta67 body splits it per-branch under the fast core rule —\n'
    '        #    the non-Fast split PRESERVED, the fast branch names the\n'
    '        #    easylist-only deferral)\n'
    + pair(pair6a_old, pair6a_new) + '\n'
    + pair(pair6b_old, pair6b_new) + '\n'
    + pair(pair6c_old, pair6c_new) + '\n'
    '        # 7. test_v1483\'s per-key builtinList pin -> the beta67 key\n'
    '        #    param (the beta33 ladder\'s law rides, the call gained\n'
    '        #    the key)\n'
    + pair(pair7_old, pair7_new) + '\n'
    '        # 8. preset_probe_beta63\'s fast-no-stage pin -> the beta67 law\n'
    + pair(pair8_old, pair8_new) + '\n'
)

s = s.replace(anchor, extra_pairs + anchor, 1)
open(p, 'w', encoding='utf8').write(s)
print('5 re-point pairs appended to the sweep')
